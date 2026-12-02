#!/usr/bin/env python3
"""Claude Code PreToolUse hook that checks cloud commands before an agent runs them.

Reads pass through to the engineer's own Claude Code permission settings, except reads that
can print a secret, which ask. A change to a named non-production target asks. A change aimed
at production, or one that does not have a target, is denied.

The hook reads the command text only. It never runs the command and makes no network call.
It is a safety net for accidental actions, not a security boundary.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import sys
from collections.abc import Iterator, Mapping

# How to read each tool: where its verb sits among the positional words (None means the first
# word that looks like a verb), which flags and environment variables name a target, and which
# verbs only read.
TOOLS = {
    "aws": {
        "verb_at": 1,
        "target_flags": ("--profile",),
        "target_env": ("AWS_PROFILE",),
        "reads": re.compile(r"^(describe|list|get|head|ls|wait|tail|filter|query|scan|batch-get|"
                            r"assume-role|login)(-|$)"),
    },
    "gcloud": {
        "verb_at": None,
        "target_flags": ("--project",),
        "target_env": ("CLOUDSDK_CORE_PROJECT",),
        "reads": re.compile(r"^(list|describe|info|version|ls|cat|read|access|login|get-[\w-]+|"
                            r"print-[\w-]+)$"),
    },
    "az": {
        "verb_at": None,
        "target_flags": ("--subscription",),
        "target_env": ("AZURE_SUBSCRIPTION_ID",),
        "reads": re.compile(r"^(list|show|version|exists|what-if|validate|login|clear|"
                            r"(get|list|show)-[\w-]+)$"),
    },
    "kubectl": {
        "verb_at": 0,
        "target_flags": ("--context",),
        "target_env": (),
        "reads": re.compile(r"^(get|describe|logs|top|explain|version|api-resources|api-versions|"
                            r"cluster-info|diff|auth|config|events|wait|rollout (status|history))$"),
    },
    "helm": {
        "verb_at": 0,
        "target_flags": ("--kube-context",),
        "target_env": (),
        "reads": re.compile(r"^(list|ls|status|get|history|show|search|template|lint|version|env|"
                            r"repo|diff|pull|dependency|registry|plugin|completion)$"),
    },
    "terraform": {
        "verb_at": 0,
        "target_flags": ("-chdir", "-var-file"),
        "target_env": ("TF_WORKSPACE",),
        "reads": re.compile(r"^(plan|show|validate|output|version|fmt|providers|graph|init|"
                            r"console|test|state (list|show|pull)|workspace (list|show|select))$"),
    },
}
TOOLS["tofu"] = TOOLS["terraform"]

# Subcommands whose second word decides whether they read or change.
TWO_WORD_VERBS = {"kubectl": {"rollout"}, "terraform": {"state", "workspace"},
                  "tofu": {"state", "workspace"}}

# gcloud and az put the verb after a variable number of group words, so look for one of these.
CHANGE_VERBS = re.compile(
    r"^(create|delete|update|set|add|remove|deploy|apply|start|stop|restart|reset|resize|import|"
    r"export|attach|detach|enable|disable|scale|move|rename|patch|replace|run|purge|ssh)(-|$)")

AWS_SECRET_VERBS = {
    "get-secret-value", "get-parameter", "get-parameters", "get-parameters-by-path",
    "get-session-token", "get-federation-token", "assume-role", "assume-role-with-saml",
    "assume-role-with-web-identity", "get-login-password", "get-token", "get-authorization-token",
    "get-password-data", "get-role-credentials", "get-function-configuration", "get-api-key"}

# Flags that take a separate value, so the value is not mistaken for a positional word.
VALUE_FLAGS = {
    "--profile", "--region", "--output", "--query", "--endpoint-url", "--cli-read-timeout",
    "--cli-connect-timeout", "--ca-bundle", "--color", "--context", "--kube-context", "--kubeconfig",
    "--namespace", "-n", "--as", "--token", "--server", "--cluster", "--user", "-l", "--selector",
    "-c", "--container", "-o", "--project", "--account", "--configuration", "--format", "--zone",
    "--subscription", "--resource-group", "-g"}

# Every word in the command is checked, not just the target, because production often shows up
# in a bucket name, a path or a resource group. A digit next to the word still counts (prod2).
PRODUCTION = re.compile(r"(?<![a-z])(prod|prd|production|live|preprod|pre-prod|dr)(?![a-z])", re.I)

WRAPPERS = {"sudo", "doas", "env", "command", "exec", "time", "nohup", "nice", "ionice", "stdbuf",
            "timeout", "watch", "xargs", "do", "then", "else", "elif", "if", "while", "until", "!",
            "{", "}"}
WRAPPER_VALUE_FLAGS = {"-u", "-g", "-C", "-I", "-n", "-P", "-L"}
SHELLS = {"bash", "sh", "zsh"}
SUBSTITUTION = "__guard_substitution__"
ENV_ASSIGNMENT = re.compile(r"^[A-Za-z_]\w*=")
ANY_TOOL = re.compile(r"\b(aws|gcloud|az|kubectl|helm|terraform|tofu)\b")


def strictest(decisions: list[tuple[str, str] | None]) -> tuple[str, str] | None:
    found = [d for d in decisions if d]
    return min(found, key=lambda d: d[0] != "deny") if found else None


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
    """Split a command line at newlines, ;, &&, ||, | and the like, keeping quoted text whole.

    shlex alone treats a newline as a space and # as a comment anywhere, so both are handled
    here. Without that, "kubectl get pods" on one line would hide a delete on the next.
    """
    lexer = shlex.shlex(command, posix=True, punctuation_chars="();<>|&\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    current: list[str] = []
    comment = False
    for token in lexer:
        if comment and "\n" not in token:
            continue
        if token and all(c in "();<>|&\n" for c in token):
            yield current
            current, comment = [], False
        elif token.startswith("#"):
            comment = True
        else:
            current.append(token)
    yield current


def unwrap(words: list[str]) -> tuple[list[str], dict[str, str]]:
    """Drop leading VAR=value words, shell keywords and wrappers such as sudo or timeout."""
    env: dict[str, str] = {}
    while words:
        first = words[0]
        if ENV_ASSIGNMENT.match(first):
            name, _, value = first.partition("=")
            env[name] = value
        elif first == "-S" and len(words) > 1:  # env -S "command"
            return ["eval", *words[1:]], env
        elif first in WRAPPER_VALUE_FLAGS and len(words) > 1:
            words = words[1:]
        elif not (os.path.basename(first) in WRAPPERS or first.startswith("-")
                  or re.fullmatch(r"\d+[smhd]?", first)):
            break
        words = words[1:]
    return words, env


def inner_command(words: list[str]) -> str | None:
    """The command run by bash -c, eval, env -S, find -exec or aws-vault exec, if any."""
    program = os.path.basename(words[0])
    if program in SHELLS:
        for i, word in enumerate(words[1:-1], start=1):
            if re.fullmatch(r"-[A-Za-z]*c[A-Za-z]*", word):
                return words[i + 1]
    if program == "eval":
        return " ".join(words[1:])
    if program == "find" and "-exec" in words:
        rest = words[words.index("-exec") + 1:]
        return " ".join(shlex.quote(w) for w in rest if w not in ("{}", ";", "+"))
    if program == "aws-vault" and len(words) > 3:
        rest = words[words.index("--") + 1:] if "--" in words else words[3:]
        return f"AWS_PROFILE={shlex.quote(words[2])} " + " ".join(shlex.quote(w) for w in rest)
    return None


def parse(tool: str, words: list[str], env: Mapping[str, str]) -> tuple[str, list[str], list[str]]:
    rules = TOOLS[tool]
    positional, targets = [], []
    skip = False
    for i, word in enumerate(words[1:], start=1):
        if skip:
            skip = False
            continue
        flag, has_value, value = word.partition("=")
        if flag in rules["target_flags"]:
            targets.append(value if has_value else (words[i + 1] if i + 1 < len(words) else ""))
        if word.startswith("-"):
            skip = flag in VALUE_FLAGS and not has_value
            continue
        positional.append(word)
    targets += [env[name] for name in rules["target_env"] if env.get(name)]

    if rules["verb_at"] is None:
        verb = next((w for w in positional if rules["reads"].match(w) or CHANGE_VERBS.match(w)), "")
    else:
        verb = positional[rules["verb_at"]] if len(positional) > rules["verb_at"] else ""
        if verb in TWO_WORD_VERBS.get(tool, ()) and len(positional) > 1:
            verb = f"{verb} {positional[1]}"
    return verb, positional, targets


def reads_secret(tool: str, verb: str, positional: list[str], words: list[str]) -> bool:
    # Split words like "pods,secrets" and "Secret/db" so the resource type is still seen.
    parts = {p for w in positional for p in re.split(r"[,/.]", w.lower()) if p}
    if tool == "aws":
        return verb in AWS_SECRET_VERBS or positional[:2] == ["configure", "get"]
    if tool == "gcloud":
        return ("secrets" in positional and verb == "access") or verb.endswith("-token") \
            or verb == "get-credentials"
    if tool == "az":
        return ("keyvault" in positional and bool({"secret", "key", "certificate"} & parts)) \
            or verb in ("get-access-token", "get-credentials") \
            or bool({"keys", "credential", "appsettings"} & set(positional))
    if tool == "kubectl":
        return bool({"secret", "secrets"} & parts) or (verb == "config" and "--raw" in words)
    if tool == "helm":
        return verb == "get" and positional[1:2] in (["values"], ["all"], ["manifest"])
    return verb in ("state show", "state pull") \
        or (verb in ("output", "show") and ("-raw" in words or "-json" in words))


def check_cloud_command(tool: str, words: list[str], env: Mapping[str, str]) -> tuple[str, str] | None:
    if {"--help", "-h", "--version", "-version"} & set(words):
        return None
    if any(w.startswith("--dry-run") and w != "--dry-run=none" for w in words):
        return None
    verb, positional, targets = parse(tool, words, env)
    if positional[-1:] == ["help"]:
        return None

    s3_download = (tool == "aws" and positional[:1] == ["s3"] and verb in ("cp", "sync")
                   and not positional[-1].startswith("s3://"))
    if TOOLS[tool]["reads"].match(verb) or s3_download:
        if reads_secret(tool, verb, positional, words):
            return "ask", f"`{tool} {verb}` can print a secret or a credential."
        return None

    if any(t.startswith("$") or "`" in t or SUBSTITUTION in t for t in targets):
        return "deny", ("the target is a shell variable or a command, so it cannot be checked. "
                        "Do not retry. Ask the user for the literal target name.")
    if any(PRODUCTION.search(w) for w in words + targets):
        return "deny", "this change is aimed at production. Do not retry. Ask the user to run it themselves."
    if not targets:
        names = ", ".join(TOOLS[tool]["target_flags"] + TOOLS[tool]["target_env"])
        return "deny", (f"this change does not have a target, so it is treated as production. Do not "
                        f"retry without one. Ask the user which non-production target to use with {names}.")
    return "ask", f"`{tool} {verb}` changes cloud resources in {', '.join(targets)}."


def check_words(words: list[str], env: Mapping[str, str]) -> tuple[str, str] | None:
    words, inline_env = unwrap(words)
    if not words:
        return None
    if inline_env:
        env = {**env, **inline_env}
    inner = inner_command(words)
    if inner is not None:
        return check_command(inner, env)
    tool = os.path.basename(words[0])
    return check_cloud_command(tool, words, env) if tool in TOOLS else None


def check_command(command: str, env: Mapping[str, str]) -> tuple[str, str] | None:
    """Return ("ask" or "deny", reason) for a command line, or None to let it through."""
    if not ANY_TOOL.search(command):
        return None
    outer, bodies = substitutions(command)
    try:
        decisions = [check_words(words, env) for words in simple_commands(outer)]
    except ValueError:  # unbalanced quotes
        return "ask", "the command could not be parsed, so it needs your approval."
    return strictest(decisions + [check_command(body, env) for body in bodies])


def main() -> int:
    try:
        command = json.load(sys.stdin)["tool_input"]["command"]
    except (ValueError, KeyError, TypeError) as exc:
        # Fail open on unreadable input. Blocking here would block every shell command.
        print(f"Cloud execution guard: could not read the hook input ({type(exc).__name__}), "
              "so the command was not checked.", file=sys.stderr)
        return 1
    if not isinstance(command, str):
        return 0
    try:
        decision = check_command(command, os.environ)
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
