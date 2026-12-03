#!/usr/bin/env python3
"""Claude Code PreToolUse hook that checks cloud commands before an agent runs them.

Reads pass through to the engineer's own Claude Code permission settings, except reads that
can print a secret, which ask. A change to a named non-production target asks. A change aimed
at production, or one that does not have a target, is denied.

The hook reads the command text only and does not execute the command or make any network
calls. It is a safety net for accidental actions, not a security boundary. When the command can
be read two ways, it takes the stricter reading, and a cloud tool found anywhere in a command is
checked even when an unfamiliar wrapper comes first.
"""
from __future__ import annotations

import codecs
import json
import os
import re
import shlex
import sys
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field, replace
from urllib.parse import urlparse

# Words that mark production. Every word on the command line is checked whenever the line makes
# a change, because production often shows up in a bucket name, a path, a cd or a variable. A
# digit next to the word still counts (prod2), a letter does not (product). CamelCase names are
# split first, so AcmeProd counts. dr must stand alone and prd must not follow a digit, so pod
# suffixes such as 6b7f9c-2dr5k and 2prd5 do not count. A name after non-, non_ or non, such as
# acme-non-prod or AcmeNonProd, is not production.
_NOT_NON = r"(?<!non-)(?<!non_)(?<!non )"
PRODUCTION = re.compile(
    _NOT_NON + r"(?<![a-z])(prod|production|live|preprod|pre-prod)(?![a-z])"
    r"|" + _NOT_NON + r"(?<![a-z0-9])prd(?![a-z])"
    r"|(?<![a-z0-9])dr(?![a-z0-9])", re.IGNORECASE)

# Words that mark a non-production environment. A terraform folder, var file, workspace or
# backend config counts as a target only when its name contains one of these. Add your own.
NON_PRODUCTION = re.compile(
    r"(?<![a-z])(dev|development|test|testing|staging|stage|stg|uat|qa|sit|perf|sandbox|sbx|"
    r"nonprod|non-prod)(?![a-z])", re.IGNORECASE)

# kubectl, helm and terraform reads, as exact command paths. Anything else is a change.
READ_PATHS = {
    "kubectl": {"get", "describe", "logs", "top", "explain", "version", "api-resources",
                "api-versions", "cluster-info", "diff", "events", "wait", "kustomize", "completion",
                "port-forward", "proxy", "auth can-i", "auth whoami", "rollout status", "rollout history",
                "config view", "config get-contexts", "config current-context",
                "config get-clusters", "config get-users", "config use-context",
                "config set-context", "plugin list"},
    "helm": {"list", "ls", "status", "get", "history", "hist", "show", "inspect", "search",
             "template", "lint", "version", "env", "diff", "pull", "fetch", "dependency", "dep",
             "dependencies", "repo", "registry", "plugin", "completion", "package", "create",
             "verify"},
    "terraform": {"plan", "show", "validate", "output", "version", "fmt", "providers", "graph",
                  "console", "get", "login", "logout", "init", "state list", "state show",
                  "state pull", "workspace list", "workspace show"},
}
READ_PATHS["kubecolor"] = READ_PATHS["kubectl"]
READ_PATHS["tofu"] = READ_PATHS["terraform"]
TWO_WORD = {"auth", "rollout", "config", "plugin", "state", "workspace"}  # kubectl and terraform

# aws operation names are consistent, so a prefix is enough. gcloud and az put the verb after
# group words, so the first word that looks like a verb is used (see find_verb).
READ_VERBS = {
    "aws": re.compile(r"^(describe|list|get|head|ls|wait|tail|filter|query|scan|batch-get|"
                      r"assume-role|login|presign|update-kubeconfig|validate-template|"
                      r"export-credentials)(-|$)"),
    "gcloud": re.compile(r"^(list|describe|info|version|ls|cat|read|access|login|get-[\w-]+|"
                         r"print-[\w-]+|list-[\w-]+|search-[\w-]+)$"),
    "az": re.compile(r"^(list|show|version|exists|what-if|validate|login|clear|query|"
                     r"(get|list|show)-[\w-]+)$"),
}
CHANGE_VERBS = re.compile(
    r"^(create|delete|update|set|add|remove|deploy|apply|start|stop|restart|reset|resize|import|"
    r"export|attach|detach|enable|disable|scale|move|rename|patch|replace|run|purge|ssh|upload|"
    r"install|upgrade|rollback|uninstall|regenerate|renew|rotate|call|publish|execute|cp|mv|rm|"
    r"rsync|submit|pause|resume|cancel|pull|ack|connect|scp|failover|promote|restore|clone)(-|$)")
GCLOUD_TRACKS = {"alpha", "beta", "preview"}
GCLOUD_VERB_LIKE_GROUPS = {"run", "deploy"}

TARGET_FLAGS = {"aws": ("--profile",), "gcloud": ("--project",), "az": ("--subscription",),
                "kubectl": ("--context",), "kubecolor": ("--context",), "helm": ("--kube-context",),
                "terraform": ("-chdir", "-var-file", "-backend-config"),
                "tofu": ("-chdir", "-var-file", "-backend-config")}
# az has no subscription variable: it uses the default set by az login or az account set.
TARGET_ENV = {"aws": ("AWS_PROFILE",), "gcloud": ("CLOUDSDK_CORE_PROJECT",),
              "terraform": ("TF_WORKSPACE",), "tofu": ("TF_WORKSPACE",)}
# AWS reads keys from these before AWS_PROFILE, so the profile no longer names the account.
AWS_KEY_ENV = ("AWS_ACCESS_KEY_ID", "AWS_SESSION_TOKEN")
TOOLS = set(READ_PATHS) | set(READ_VERBS)

AWS_SECRET_VERBS = {
    "get-secret-value", "batch-get-secret-value", "get-parameter", "get-parameters",
    "get-parameters-by-path", "get-parameter-history", "get-session-token", "get-federation-token",
    "assume-role", "assume-role-with-saml", "assume-role-with-web-identity", "get-login-password",
    "get-token", "get-authorization-token", "get-password-data", "get-function",
    "get-function-configuration", "get-api-key", "get-api-keys", "list-api-keys",
    "get-instance-access-details", "get-connection", "describe-task-definition",
    "export-credentials", "describe-instance-attribute", "describe-configuration-settings",
    "batch-get-projects", "describe-job-definitions"}
AZ_SECRET_WORDS = {"show-connection-string", "list-keys", "list-publishing-credentials",
                   "list-publishing-profiles", "get-access-token", "get-credentials", "keys", "key",
                   "admin-key", "query-key", "connection-string", "credential", "appsettings",
                   "--expose-token", "--show-values", "--resolve-keyvault"}

# Flags known to take a separate value, and switches known to take none. For any other flag
# followed by a bare word, the word is read both ways and the stricter result wins.
VALUE_FLAGS = {
    "--profile", "--region", "--output", "--query", "--endpoint-url", "--cli-read-timeout",
    "--cli-connect-timeout", "--ca-bundle", "--color", "--context", "--kube-context",
    "--kubeconfig", "--namespace", "-n", "--as", "--token", "--server", "--cluster", "--user",
    "-l", "--selector", "-c", "--container", "-o", "-f", "--filename", "--request-timeout",
    "-v", "--v", "--project", "--account", "--configuration", "--format", "--zone", "--verbosity",
    "--impersonate-service-account", "--billing-project", "--flags-file", "--trace-token",
    "--subscription", "--resource-group", "-g", "--name", "--version", "--values", "--set",
    "--exclude", "--include", "--acl", "--cache-control", "--content-type", "--sse",
    "--storage-class", "--metadata", "--metadata-directive", "--expected-size", "--grants"}
SWITCHES = {"--no-cli-pager", "--debug", "--no-verify-ssl", "--no-paginate", "--no-sign-request",
            "--insecure-skip-tls-verify", "--warnings-as-errors", "--quiet", "-q", "--log-http",
            "--verbose", "--only-show-errors", "--recursive", "--dryrun", "--force", "--wait",
            "-or-create", "-auto-approve", "-input", "-lock", "-upgrade"}
DRY_RUNS = {"--dry-run", "--dry-run=client", "--dry-run=server", "--dry-run=true"}
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "localstack", "localhost.localstack.cloud"}

# Wrappers that run the rest of their words as a command, with the flags of each that take a
# value. A cloud tool behind any other wrapper is still found by the fallback in check_words.
WRAPPERS = {
    "sudo": {"-u", "-g", "-C", "-h", "-p", "-r", "-t", "-U", "-D", "-R", "-T"},
    "doas": {"-u", "-C"}, "env": {"-u", "-C"}, "command": set(), "exec": {"-a"}, "time": set(),
    "nohup": set(), "nice": {"-n"}, "ionice": {"-c", "-n", "-p"}, "stdbuf": {"-i", "-o", "-e"},
    "timeout": {"-s", "-k"}, "gtimeout": {"-s", "-k"}, "caffeinate": {"-t", "-w"},
    "setsid": set(), "unbuffer": set(), "chronic": set(), "coproc": set(),
    "xargs": {"-I", "-L", "-n", "-P", "-s", "-d", "-a", "-E"},
}
AWS_VAULT_VALUE_FLAGS = {"-d", "--duration", "--region", "--mfa-token", "-t", "--prompt", "--backend"}
KEYWORDS = {"do", "then", "else", "elif", "if", "while", "until", "!", "{", "}"}
MARKS = {"&&", "||", "|", "&"}
SHELLS = {"bash", "sh", "zsh", "dash", "ksh", "fish"}
# Programs that never run their arguments, so a cloud tool name among them is just text.
NON_RUNNING = {"echo", "printf", "grep", "egrep", "fgrep", "rg", "ag", "which", "whereis", "type",
               "man", "cat", "less", "more", "head", "tail", "git", "gh", "sed", "awk", "ls",
               "test", "[", "[[", "jq", "yq", "wc", "sort", "uniq", "cut", "tr", "file", "stat",
               "brew", "touch", "mkdir", "cp", "mv", "rm", "diff", "tee", "basename", "dirname",
               "realpath", "readlink", "code", "vim", "nano", "open", "install", "asdf", "mise",
               "checkov", "tflint", "tfsec", "terrascan", "pytest", "python", "python3", "pip"}
REDIRECTS = {">", ">>", "<", ">&", "&>", "&>>", ">|", "<>", "<<"}
SUBSTITUTION = "__guard_substitution__"
CLEAR_ENV, UNSET = "__guard_clear_env__", "__guard_unset__"  # markers from env -i and env -u
ENV_ASSIGNMENT = re.compile(r"^[A-Za-z_]\w*=")
DURATION = re.compile(r"\d+(\.\d+)?[smhd]?")
ANY_TOOL = re.compile(r"\b(aws|gcloud|az|kubectl|kubecolor|helm|terraform|tofu)\b")
MAX_COMMAND = 200_000
PRODUCTION_DENIAL = ("deny", ("this change is aimed at production. Do not retry. "
                              "Ask the user to run it themselves."))


class ShellParseError(Exception):
    """shlex could not split the command, usually because a quote is not closed."""


@dataclass
class Shell:
    """Folder and environment state that a ( ... ) subshell saves and restores."""

    env: dict[str, str]
    cd: str = ""                 # absolute folder from cd or pushd, when it can be worked out
    folder_unknown: bool = False  # after popd, cd - or a bare cd
    env_unknown: bool = False     # after source, eval, set -a or export of a substitution


@dataclass
class Line:
    """What the checks learn about the whole command line as they read it."""

    cwd: str = ""
    words: list[str] = field(default_factory=list)
    tool_words: set[str] = field(default_factory=set)  # verbs, not targets, for the production check
    folders: list[str] = field(default_factory=list)   # the terraform folders changes used
    change: bool = False                               # some command on the line changes something


def is_production(text: str) -> bool:
    return bool(PRODUCTION.search(re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)))


def is_non_production(text: str) -> bool:
    return bool(NON_PRODUCTION.search(re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)))


def strictest(decisions):
    """Deny beats ask beats pass. Ask reasons are joined so the prompt names every change."""
    found = [d for d in decisions if d]
    denials = [d for d in found if d[0] == "deny"]
    if denials:
        return denials[0]
    reasons = list(dict.fromkeys(d[1] for d in found))
    return ("ask", " ".join(reasons)) if reasons else None


def decode_ansi(body: str) -> str:
    try:
        return codecs.decode(body.encode("latin-1", "backslashreplace"), "unicode_escape")
    except (UnicodeDecodeError, ValueError):
        return body


def strip_shell_noise(command: str):
    """Join backslash line continuations, drop # comments and cut out heredoc bodies.

    Quotes are tracked through $(...) so a heredoc inside a commit message is found. $'...' is
    decoded and $((...)) is left alone. Returns the cleaned text, the bodies of heredocs fed to a
    shell (run as commands), the bodies of other unquoted heredocs (only their $(...) runs) and
    the text of every heredoc body (scanned for production words).
    """
    out, shell_bodies, live_bodies, all_bodies = [], [], [], []
    stack = ["top"]          # top, dq (double quotes), sq (single quotes), sub ($(...)), bt
    pending = []             # heredocs opened on the current line: (end word, strip tabs, kind)
    segment_start = 0        # index in out where the current simple command began
    shell_checked = (-1, False)  # (segment_start, feeds a shell) so each command is checked once
    i, n = 0, len(command)
    while i < n:
        ch, ctx = command[i], stack[-1]
        if ctx == "sq":
            if ch == "'":
                stack.pop()
            out.append(ch)
            i += 1
            continue
        if ch == "\\":
            if i + 1 >= n:   # a trailing backslash continues nothing
                break
            if command[i + 1] == "\n":
                i += 2
                continue
            out.append(command[i:i + 2])
            i += 2
            continue
        if ch == "\n" and pending and ctx in ("top", "sub"):
            out.append(ch)
            i += 1
            for end, strip_tabs, kind in pending:
                body = []
                while i < n:
                    line_end = command.find("\n", i)
                    line_end = n if line_end == -1 else line_end
                    text = command[i:line_end]
                    i = line_end + 1
                    if (text.lstrip("\t") if strip_tabs else text) == end:
                        break
                    body.append(text)
                text = "\n".join(body)
                all_bodies.append(text)
                if kind == "shell":
                    shell_bodies.append(text)
                elif kind == "live":
                    live_bodies.append(text)
            pending = []
            out.append("\n")
            segment_start = len(out)
            continue
        if ctx in ("top", "sub"):
            if command.startswith("$((", i) or command.startswith("((", i):  # arithmetic: << is a shift
                depth, j = 0, i + (1 if ch == "$" else 0)
                while j < n:
                    depth += {"(": 1, ")": -1}.get(command[j], 0)
                    j += 1
                    if depth == 0:
                        break
                out.append(command[i:j])
                i = j
                continue
            if command.startswith("$'", i):  # ANSI-C quoting: \' does not end it
                j = i + 2
                while j < n and command[j] != "'":
                    j += 2 if command[j] == "\\" else 1
                out.append(shlex.quote(decode_ansi(command[i + 2:j])))
                i = j + 1
                continue
            if ch == "#" and (not out or out[-1][-1:] in " \t\n;|&("):
                while i < n and command[i] != "\n":
                    i += 1
                continue
            if command.startswith("<<", i) and not command.startswith("<<<", i):
                m = re.match(r"<<(-?)\s*(['\"]?)\\?([A-Za-z0-9_.-]+)\2", command[i:])
                if m:
                    if shell_checked[0] != segment_start:
                        shell_checked = (segment_start, heredoc_feeds_shell("".join(out[segment_start:])))
                    if shell_checked[1]:
                        kind = "shell"
                    else:
                        kind = "quoted" if m.group(2) else "live"
                    pending.append((m.group(3), m.group(1) == "-", kind))
                    out.append(command[i:i + m.end()])
                    i += m.end()
                    continue
            prev_ch, next_ch = command[i - 1:i], command[i + 1:i + 2]
            in_redirect = (ch == "&" and (prev_ch in "<>" or next_ch == ">")) \
                or (ch == "|" and prev_ch == ">")  # 2>&1, &>log and >|file are redirects
            if ch in ";|&(\n" and not in_redirect:
                segment_start = len(out) + 1
            if ch == "'":
                stack.append("sq")
            elif ch == '"':
                stack.append("dq")
            elif ch == ")" and ctx == "sub":
                stack.pop()
        elif (ctx == "dq" and ch == '"') or (ctx == "bt" and ch == "`"):
            stack.pop()
        if ctx in ("top", "sub", "dq") and command.startswith("$(", i):
            stack.append("sub")
            out.append("$(")
            i += 2
            segment_start = len(out)
            continue
        if ctx in ("top", "sub", "dq") and ch == "`":
            stack.append("bt")
        out.append(ch)
        i += 1
    return "".join(out), shell_bodies, live_bodies, all_bodies


def heredoc_feeds_shell(segment: str) -> bool:
    """True when the command taking a heredoc is a shell, as in timeout 600 bash <<'EOF'."""
    words, _ = unwrap(segment.split())
    return bool(words) and os.path.basename(words[0]) in SHELLS


def substitutions(command: str) -> tuple[str, list[str]]:
    """Replace each $(...) and `...` outside single quotes with a marker, and return the bodies.

    The bodies are checked as commands of their own. The marker keeps the outer command's shape,
    so a target given as a substitution can be recognised and refused.
    """
    out, bodies = [], []
    quote = ""
    i = 0
    while i < len(command):
        ch = command[i]
        if ch == "\\" and quote != "'":
            out.append(command[i:i + 2])
            i += 2
            continue
        if quote != '"' and ch == "'":
            quote = "" if quote == "'" else "'"
        elif quote != "'" and ch == '"':
            quote = "" if quote == '"' else '"'
        elif quote != "'" and (command.startswith("$(", i) or ch == "`"):
            start, depth = (i + 2, 1) if ch == "$" else (i + 1, 0)
            end = start
            while end < len(command):
                if ch == "`" and command[end] == "`":
                    break
                if ch == "$":
                    depth += {"(": 1, ")": -1}.get(command[end], 0)
                    if depth == 0:
                        break
                end += 1
            bodies.append(command[start:end])
            out.append(SUBSTITUTION)
            i = end + 1
            continue
        out.append(ch)
        i += 1
    return "".join(out), bodies


def simple_commands(command: str) -> Iterator[list[str]]:
    """Split a cleaned command line at newlines, ;, &&, ||, | and the like.

    A redirect such as >log stays inside its command, so flags after it are not lost. ( and ),
    and the separators &&, ||, | and &, come back as one-word markers so check_line can scope
    subshells and tell when a command may not run in the main shell.
    """
    lexer = shlex.shlex(command, posix=True, punctuation_chars="();<>|&\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    current: list[str] = []
    skip_target = False
    try:
        for token in lexer:
            if skip_target:
                skip_target = False
                continue
            if token == "<<<":  # a here-string feeds the next word to the command, so keep it
                current.append(token)
            elif token in REDIRECTS:
                skip_target = True
            elif token and all(c in "();<>|&\n" for c in token):
                yield current
                current = []
                for mark in re.findall(r"&&|\|\||[()|&]", token):
                    yield [mark]
            else:
                current.append(token)
    except ValueError as exc:
        raise ShellParseError(str(exc)) from exc
    yield current


def unwrap(words: list[str]) -> tuple[list[str], dict[str, str]]:
    """Drop leading VAR=value words, shell keywords and known wrappers with their own flags."""
    env: dict[str, str] = {}
    wrapper_flags: set[str] = set()
    in_wrapper = False
    while words:
        first = words[0]
        name = os.path.basename(first)
        if ENV_ASSIGNMENT.match(first):
            key, _, value = first.partition("=")
            env[key] = value
        elif first == "function" and len(words) > 1:
            words = words[1:]
        elif name == "watch":  # watch runs its arguments through sh -c
            rest = words[1:]
            while rest and (rest[0].startswith("-") or rest[0].isdigit()):
                rest = rest[2:] if rest[0] == "-n" else rest[1:]
            return ["eval", *rest], env
        elif name == "env" and words[1:2] == ["-S"]:  # env -S "command"
            return ["eval", *words[2:]], env
        elif name == "env" and words[1:2] in (["-i"], ["-"], ["--ignore-environment"]):
            env[CLEAR_ENV] = ""
            words = words[1:]
        elif name == "env" and words[1:2] == ["-u"] and len(words) > 2:
            env[words[2]] = UNSET
            words = words[2:]
        elif in_wrapper and first in wrapper_flags and len(words) > 1:
            words = words[1:]
        elif name in WRAPPERS:
            wrapper_flags, in_wrapper = WRAPPERS[name], True
        elif first in KEYWORDS or (in_wrapper and (first.startswith("-") or DURATION.fullmatch(first))):
            pass
        else:
            break
        words = words[1:]
    return words, env


def inner_command(words: list[str]) -> str | None:
    """The command run by a shell, eval, find -exec, aws-vault exec, a secrets runner or a tool
    version manager, if any."""
    program = os.path.basename(words[0])
    if program in SHELLS:
        for i, word in enumerate(words[1:], start=1):
            if word == "<<<" and i + 1 < len(words):
                return words[i + 1]
            if re.fullmatch(r"-[A-Za-z]*c[A-Za-z]*", word):
                rest = [w for w in words[i + 1:] if w != "--"]
                return rest[0] if rest else None
    if program == "eval":
        return " ".join(words[1:])
    if program == "find":
        for action in ("-exec", "-execdir", "-ok", "-okdir"):
            if action in words:
                rest = words[words.index(action) + 1:]
                return " ".join(shlex.quote(w) for w in rest if w not in ("{}", ";", "+"))
    if program == "aws-vault" and "exec" in words:
        after, profile, i = words[words.index("exec") + 1:], "", 0
        while i < len(after) and after[i] != "--":
            if after[i] in AWS_VAULT_VALUE_FLAGS:
                i += 2
                continue
            if not after[i].startswith("-"):
                profile = after[i]
                break
            i += 1
        rest = after[after.index("--") + 1:] if "--" in after else after[i + 1:]
        return f"AWS_PROFILE={shlex.quote(profile)} " + " ".join(shlex.quote(w) for w in rest)
    if program in ("op", "doppler", "infisical", "uv", "poetry") and words[1:2] == ["run"]:
        rest = words[words.index("--") + 1:] if "--" in words else \
            [w for w in words[2:] if not w.startswith("-")]
        return " ".join(shlex.quote(w) for w in rest)
    if (program in ("mise", "rtx") and words[1:2] in (["exec"], ["x"], ["run"])) or (
            program == "asdf" and words[1:2] == ["exec"]):
        rest = words[words.index("--") + 1:] if "--" in words else \
            [w for w in words[2:] if not w.startswith("-") and "@" not in w]
        return " ".join(shlex.quote(w) for w in rest)
    if program == "direnv" and words[1:2] == ["exec"] and len(words) > 3:
        return " ".join(shlex.quote(w) for w in words[3:])
    return None


def split_args(tool: str, words: list[str], value_unknown_flags: bool):
    """Positional words and named targets, before any --. Unknown flags may or may not take a value."""
    flags = TARGET_FLAGS.get(tool, ())
    positional, targets = [], []
    skip = False
    for i, word in enumerate(words[1:], start=1):
        if word == "--":
            break
        if skip and not word.startswith("-"):
            skip = False
            continue
        skip = False
        flag, has_value, value = word.partition("=")
        if flag in flags:
            targets.append((flag, value if has_value else (words[i + 1] if i + 1 < len(words) else "")))
        if word.startswith("-") and word != "-":  # a lone - means stdin or stdout, not a flag
            known = flag in VALUE_FLAGS or flag in flags
            skip = not has_value and flag not in SWITCHES and (known or value_unknown_flags)
            continue
        positional.append(word)
    return positional, targets


def find_verb(tool: str, positional: list[str]) -> str:
    """The word that says what the command does.

    For gcloud and az this is the first verb-like word after the group words. A verb-like group
    with a suffix, such as run-command in az vm run-command list, is passed over when a later
    word is the verb.
    """
    if tool == "aws":
        return positional[1] if len(positional) > 1 else ""
    if tool in ("gcloud", "az"):
        words = positional
        if tool == "gcloud":
            while words and words[0] in GCLOUD_TRACKS:
                words = words[1:]
            if words[:1] and words[0] in GCLOUD_VERB_LIKE_GROUPS and len(words) > 1:
                words = words[1:]
        fallback = ""
        for i, word in enumerate(words):
            if READ_VERBS[tool].match(word) or CHANGE_VERBS.match(word):
                if "-" in word and CHANGE_VERBS.match(word) and i + 1 < len(words):
                    fallback = fallback or word
                    continue
                return word
        return fallback
    verb = positional[0] if positional else ""
    if tool != "helm" and verb in TWO_WORD and len(positional) > 1:
        verb = f"{verb} {positional[1]}"
    return verb


def is_read(tool: str, verb: str, positional: list[str], words: list[str]) -> bool:
    """True when the command only reads. terraform init that moves or reconfigures state is a change."""
    if tool in ("terraform", "tofu") and verb == "init" and any(
            w.startswith(("-migrate-state", "-force-copy", "-backend-config", "-reconfigure"))
            for w in words):
        return False
    if tool in READ_PATHS:
        return verb in READ_PATHS[tool]
    if tool == "gcloud" and positional[:1] == ["config"]:
        return True  # local gcloud settings
    if tool == "aws" and positional[:1] == ["s3"] and verb in ("cp", "sync"):
        args = positional[2:]
        # A download: only the source is in S3. An access point ARN is in S3 too.
        return len(args) >= 2 and [i for i, a in enumerate(args) if a.startswith(("s3://", "arn:"))] == [0]
    return bool(READ_VERBS[tool].match(verb))


def reads_secret(tool: str, verb: str, positional: list[str], words: list[str]) -> bool:
    """True when a read can print a secret or a credential."""
    # Split words like "pods,secrets" and "Secret/db" so the resource type is still seen.
    raw_values = [w.partition("=")[2] for w in words if w.startswith("--raw=")]
    parts = {p for w in positional + raw_values for p in re.split(r"[,/.]", w.lower()) if p}
    if tool == "aws":
        return verb in AWS_SECRET_VERBS or positional[:2] == ["configure", "get"] or bool(
            re.fullmatch(r"get-[\w-]*credentials[\w-]*", verb))
    if tool == "gcloud":
        return ("secrets" in positional and verb == "access") \
            or verb.endswith(("-token", "-auth-string")) or verb == "get-credentials"
    if tool == "az":
        return ("keyvault" in positional and bool({"secret", "key", "certificate"} & parts)) \
            or bool(AZ_SECRET_WORDS & (set(positional) | set(words)))
    if tool in ("kubectl", "kubecolor"):
        raw = any(w == "--raw" or (w.startswith("--raw=") and w != "--raw=false") for w in words)
        if verb == "config view":
            return raw or "--flatten" in words
        return verb == "get" and bool({"secret", "secrets"} & parts)
    if tool == "helm":
        return verb == "get" and positional[1:2] in (["values"], ["all"], ["manifest"])
    if verb == "output":
        return len(positional) > 1 or "-raw" in words or "-json" in words
    return verb in ("state show", "state pull") or (verb == "show" and "-json" in words)


def flag_value(words: list[str], flag: str) -> str:
    """The value of a flag given as --flag=value or --flag value, or an empty string."""
    for i, word in enumerate(words):
        if word.startswith(flag + "="):
            return word.partition("=")[2]
        if word == flag and i + 1 < len(words):
            return words[i + 1]
    return ""


def skips_checks(tool: str, words: list[str], positional: list[str]) -> bool:
    """Help, version and dry runs, recognised only in the tool's own flags before any --."""
    own = set(words[:words.index("--")] if "--" in words else words)
    if len(words) == 1:  # the bare tool name prints its help
        return True
    if {"--help", "-h"} & own:
        return True
    if tool in ("terraform", "tofu") and {"-v", "-help", "-version", "--version"} & own:
        return True
    if {"--version", "-version"} & own and (tool == "aws" or not positional):
        return True
    if DRY_RUNS & own or (tool == "aws" and "--dryrun" in own):
        return True
    if tool == "aws":
        host = (urlparse(flag_value(words, "--endpoint-url")).hostname or "").lower()
        if host in LOCAL_HOSTS or host.endswith(".localhost.localstack.cloud"):
            return True  # a local emulator such as LocalStack, not a cloud account
        return positional[-1:] == ["help"] and len(positional) <= 3
    return positional[:1] == ["help"]


def folder_name(path: str) -> str:
    """The part of a folder that names it: below the git root if there is one, else the folder's
    own name. A home folder such as ~/dev must not make every project under it look non-production."""
    if not path:
        return ""
    if not os.path.isabs(path):
        return path
    probe = path
    while probe and probe != os.path.dirname(probe):
        if os.path.exists(os.path.join(probe, ".git")):  # a folder, or a file in worktrees
            return os.path.relpath(path, probe)
        probe = os.path.dirname(probe)
    return os.path.basename(path.rstrip("/")) or path


def terraform_targets(positional, targets, from_env, shell: Shell, line: Line) -> list[str]:
    """A terraform target is TF_WORKSPACE, a workspace being selected, or a folder, var file or
    backend config named for a non-production environment."""
    found = list(from_env)
    if positional[:2] == ["workspace", "select"] and len(positional) > 2:
        found.append(positional[2])
    base = "" if shell.folder_unknown else (shell.cd or line.cwd)
    for flag, value in targets:
        if flag == "-chdir":
            base = os.path.normpath(os.path.join(base, value)) if base else value
    folder = folder_name(base)
    line.folders.append(folder)
    named = [folder] + [value for flag, value in targets if flag in ("-var-file", "-backend-config")]
    found += [name for name in named if name and is_non_production(name)]
    return found


def unresolved(value: str) -> bool:
    return "$" in value or "`" in value or SUBSTITUTION in value


def classify(tool, words, shell: Shell, inline: Mapping[str, str], line: Line, *, value_unknown_flags: bool):
    """The decision for one cloud command."""
    positional, targets = split_args(tool, words, value_unknown_flags)
    verb = find_verb(tool, positional)
    if skips_checks(tool, words, positional):
        return None
    if tool in ("aws", "gcloud", "az") and verb in positional:
        shown = " ".join([tool] + positional[:positional.index(verb) + 1])
    else:
        shown = f"{tool} {verb or (positional[-1] if positional else '')}".strip()
    if is_read(tool, verb, positional, words):
        if reads_secret(tool, verb, positional, words):
            return "ask", f"`{shown}` can print a secret or a credential."
        return None

    line.change = True
    if (tool in READ_VERBS and (READ_VERBS[tool].match(verb) or CHANGE_VERBS.match(verb))) or (
            tool not in READ_VERBS and verb in READ_PATHS.get(tool, set()) | {"apply", "destroy", "delete"}):
        line.tool_words.update(verb.split())
    base = {} if shell.env_unknown or CLEAR_ENV in inline else shell.env
    env = {k: v for k, v in {**base, **inline}.items() if v != UNSET and k != CLEAR_ENV}
    from_env = [env[name] for name in TARGET_ENV.get(tool, ()) if env.get(name)]
    keys_hide_profile = tool == "aws" and any(env.get(name) for name in AWS_KEY_ENV)
    if keys_hide_profile:
        from_env = []
    if any(unresolved(value) for _, value in targets) or any(unresolved(value) for value in from_env):
        return "deny", ("the target is a shell variable or a command, so it cannot be checked. "
                        "Do not retry. Ask the user for the literal target name.")
    if tool in ("terraform", "tofu"):
        named = terraform_targets(positional, targets, from_env, shell, line)
    else:
        named = [value for _, value in targets if value] + from_env
    if not named:
        how = ", ".join(TARGET_FLAGS.get(tool, ()) + TARGET_ENV.get(tool, ()))
        if tool in ("terraform", "tofu"):
            how = "TF_WORKSPACE, or a folder or var file named for a non-production environment"
        if keys_hide_profile:
            return "deny", ("AWS access keys are set in the environment, so AWS_PROFILE does not name the "
                            "account. Do not retry without --profile. Ask the user which non-production "
                            "profile to use.")
        return "deny", (f"this change does not have a target, so it is treated as production. Do not "
                        f"retry without one. Ask the user which non-production target to use with {how}.")
    if any(is_production(name) for name in named):
        return PRODUCTION_DENIAL
    return "ask", f"`{shown}` changes cloud resources in {', '.join(named)}."


def classify_tool(words, shell: Shell, inline, line: Line):
    tool = os.path.basename(words[0])
    return strictest([classify(tool, words, shell, inline, line, value_unknown_flags=True),
                      classify(tool, words, shell, inline, line, value_unknown_flags=False)])


def check_words(words: list[str], shell: Shell, line: Line):
    """The decision for one simple command, after removing wrappers and following nested commands."""
    original = words
    words, inline = unwrap(words)
    if not words:
        return None
    program = os.path.basename(words[0])
    if program in ("type", "which") or original[:2] in (["command", "-v"], ["command", "-V"]):
        return None  # looking a program up, not running it
    inner = inner_command(words)
    if inner is not None:
        if program in SHELLS and SUBSTITUTION in inner:
            return "ask", "a shell runs code built by a substitution, so it cannot be checked."
        nested = replace(shell, env={**shell.env, **inline})
        return check_text(inner, nested, line)
    if program.startswith("$"):  # check_command only gets here when a cloud tool is on the line
        return "ask", "the command runs a program named by a variable, so it cannot be checked."
    if program in TOOLS:
        return classify_tool(words, shell, inline, line)
    if program in NON_RUNNING:
        return None
    # An unfamiliar wrapper or runner may run a cloud tool further along: check from there.
    for i, word in enumerate(words[1:], start=1):
        if os.path.basename(word) in TOOLS:
            return classify_tool(words[i:], shell, inline, line)
    return None


def track_shell_state(words: list[str], shell: Shell, line: Line, *, uncertain: bool = False) -> None:
    """Follow export, assignments, unset, source, eval, set -a, cd, pushd and popd.

    A change made after && or ||, in a pipeline or in a background job may not happen in this
    shell, so the environment or folder becomes unknown instead of taking the new value.
    """
    if not words:
        return
    head = words[0]
    changes_state = head in ("export", "declare", "typeset", "local", "unset", "cd", "pushd", "popd") \
        or all(ENV_ASSIGNMENT.match(w) for w in words)
    if uncertain and changes_state:
        if head in ("cd", "pushd", "popd"):
            shell.folder_unknown = True
        else:
            shell.env_unknown = True
        return
    if head in ("assume", "awsume", "granted") or (head == "export" and "-n" in words):
        shell.env_unknown = True
        return
    if head in ("export", "declare", "typeset", "local") or all(ENV_ASSIGNMENT.match(w) for w in words):
        exported = head == "export" or (head in ("declare", "typeset") and "-x" in words)
        for word in words:
            if ENV_ASSIGNMENT.match(word):
                key, _, value = word.partition("=")
                # A plain assignment reaches child processes only if the name is already exported.
                if exported or key in shell.env:
                    shell.env[key] = value
                if SUBSTITUTION in value:
                    shell.env_unknown = True
            elif SUBSTITUTION in word:
                shell.env_unknown = True
    elif head == "unset":
        for key in words[1:]:
            shell.env.pop(key, None)
    elif head in ("source", ".", "eval") or (head == "set" and ({"-a", "allexport"} & set(words))):
        shell.env_unknown = True
    elif head in ("terraform", "tofu") and words[1:3] == ["workspace", "select"]:
        name = next((w for w in words[3:] if not w.startswith("-")), "")
        if name:
            shell.env["TF_WORKSPACE"] = name
    elif head in ("cd", "pushd"):
        target = next((w for w in words[1:] if not w.startswith("-") or w == "-"), "")
        if target in ("", "-") or target.startswith("~") or unresolved(target):
            shell.folder_unknown = True
        else:
            base = shell.cd or line.cwd
            shell.cd = os.path.normpath(os.path.join(base, target)) if base else target
            shell.folder_unknown = False
    elif head == "popd":
        shell.folder_unknown = True


def check_line(command: str, shell: Shell, line: Line):
    """Check each simple command of a cleaned line in order, scoping ( ... ) subshells."""
    outer, bodies = substitutions(command)
    saved: list[Shell] = []
    decisions = []
    items = list(simple_commands(outer))
    for index, words in enumerate(items):
        if words in (["&&"], ["||"], ["|"], ["&"]):
            continue
        if words == ["("]:
            saved.append(replace(shell, env=dict(shell.env)))
            continue
        if words == [")"]:
            if saved:
                restored = saved.pop()
                shell.env, shell.cd = restored.env, restored.cd
                shell.folder_unknown, shell.env_unknown = restored.folder_unknown, restored.env_unknown
            continue
        line.words.extend(words)
        decisions.append(check_words(words, shell, line))
        before = next((w[0] for w in reversed(items[:index]) if w), "")  # what directly precedes
        after = next((w[0] for w in items[index + 1:] if w), "")           # and what follows
        uncertain = before in ("&&", "||", "|") or after in ("|", "&")
        track_shell_state(words, shell, line, uncertain=uncertain)
    for body in bodies:
        decisions.append(check_text(body, replace(shell, env=dict(shell.env)), line))
    return strictest(decisions)


def check_text(command: str, shell: Shell, line: Line):
    """Clean a piece of shell text, then check it, its shell-fed heredocs and their substitutions."""
    cleaned, shell_bodies, live_bodies, all_bodies = strip_shell_noise(command)
    for body in all_bodies:
        line.words.extend(body.split())
    try:
        decisions = [check_line(cleaned, shell, line)]
    except ShellParseError:  # unbalanced quotes: check each line alone, with quotes removed
        decisions = []
        for part in cleaned.splitlines():
            flat = part.replace("'", " ").replace('"', " ").replace("\\", " ")
            try:
                decisions.append(check_line(flat, replace(shell, env=dict(shell.env)), line))
            except ShellParseError:
                continue
        found = strictest(decisions)
        decisions = [found if found and found[0] == "deny" else
                     ("ask", "the command could not be parsed, so it needs your approval.")]
    decisions += [check_text(body, replace(shell, env=dict(shell.env)), line) for body in shell_bodies]
    decisions += [check_text(sub, replace(shell, env=dict(shell.env)), line)
                  for body in live_bodies for sub in substitutions(body)[1]]
    return strictest(decisions)


def check_command(command: str, env: Mapping[str, str], cwd: str = ""):
    """Return ("ask" or "deny", reason) for a command line, or None to let it through."""
    if not ANY_TOOL.search(command):
        return None
    if len(command) > MAX_COMMAND:
        return "ask", "the command is too long to check, so it needs your approval."
    line = Line(cwd=cwd)
    decision = check_text(command, Shell(env=dict(env)), line)
    # Once the line changes something, a production word anywhere on it decides.
    scanned = [w for w in line.words if w not in line.tool_words] + line.folders + [folder_name(cwd)]
    if line.change and any(is_production(w) for w in scanned):
        return PRODUCTION_DENIAL
    return decision


def main() -> int:
    try:
        event = json.load(sys.stdin)
        command = event["tool_input"]["command"]
    except (ValueError, KeyError, TypeError) as exc:
        # Fail open on unreadable input. Blocking here would block every shell command.
        print(f"Cloud execution guard: could not read the hook input ({type(exc).__name__}), "
              "so the command was not checked.", file=sys.stderr)
        return 1
    if not isinstance(command, str):
        return 0
    cwd = event.get("cwd") if isinstance(event.get("cwd"), str) else ""
    try:
        decision = check_command(command, os.environ, cwd)
    except Exception as exc:
        # Fail closed on a bug in the checks. A cloud change must not slip through unseen.
        decision = "ask", f"the check failed ({type(exc).__name__}), so it needs your approval."
    if decision:
        action, reason = decision
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": action,
            "permissionDecisionReason": f"Cloud execution guard: {reason}",
        }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
