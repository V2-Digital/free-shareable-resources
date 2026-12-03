# Cloud Execution Guard

A Claude Code hook that checks each shell command before your agent runs it. It finds the cloud tools in the command and works out whether the command reads or changes something. For a change, it checks which account, project or cluster it is aimed at. Reads go ahead, changes to non-production ask for your approval, and changes aimed at production are blocked.

Use it when your agent works with your own cloud credentials, so the risk of the agent changing production by mistake is greatly reduced. It is a safety net for accidental actions, not a security boundary. Best practice is still to give agents identities of their own, with access strictly limited to what they need, preferably read-only.

## What It Does

For each shell command it:

1. Finds `aws`, `gcloud`, `az`, `kubectl` (or `kubecolor`), `helm`, `terraform` or `tofu`, including behind wrappers such as `sudo`, `timeout` or `op run --`.
2. Works out whether the command only reads, reads a secret, or changes something.
3. Finds the target of a change from a flag such as `--context` or a variable such as `AWS_PROFILE`.
4. For a change, checks every word on the command line and the working folder for production names such as prod or live.

When a command can be read two ways, it takes the stricter reading. It reads only the command text, the environment variables and the working folder. It does not execute the command or make any network calls.

## Decisions

| Decision | When | Example |
|---|---|---|
| Passed Through | A read. It is passed through to your Claude Code permission settings and handled by the rules defined there. | `aws s3 ls` |
| Needs Approval | A read that can print a secret | `gcloud secrets versions access latest --secret db` |
| Needs Approval | A change to a named non-production target | `az vm delete -g rg -n vm-1 --subscription sub-staging` |
| Denied | A change aimed at production | `kubectl delete pod web-1 --context prod-melb` |
| Denied | A change that does not have a target, so it could hit production | `terraform apply` |

A denial tells the agent not to retry and to ask you. Every reason starts with "Cloud execution guard:".

Help, version and dry-run commands are passed through without checks, and so are aws commands sent to a local emulator such as LocalStack on `localhost` or `localhost.localstack.cloud`.

## Requirements

- Claude Code
- Python 3.11 or later, standard library only

## Installation

1. Copy `cloud_execution_guard.py` to `~/.claude/hooks/cloud_execution_guard.py`.
2. Add this to `~/.claude/settings.json`. If the file already has a `hooks` section, add the `PreToolUse` item to it.

   ```json
   {
     "hooks": {
       "PreToolUse": [
         {
           "matcher": "Bash",
           "hooks": [
             { "type": "command", "command": "python3 \"$HOME/.claude/hooks/cloud_execution_guard.py\"" }
           ]
         }
       ]
     }
   }
   ```

3. Start a new Claude Code session, so you know the hook is loaded.

## Check It Works

Run each step one at a time.

1. Check that a change with no target is denied:

   ```sh
   echo '{"tool_input":{"command":"kubectl delete pod web-1"}}' \
     | python3 ~/.claude/hooks/cloud_execution_guard.py
   ```

   It should print:

   ```json
   {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "Cloud execution guard: this change does not have a target, so it is treated as production. Do not retry without one. Ask the user which non-production target to use with --context."}}
   ```

2. Check that a change to a named non-production target asks for approval:

   ```sh
   echo '{"tool_input":{"command":"kubectl delete pod web-1 --context staging"}}' \
     | python3 ~/.claude/hooks/cloud_execution_guard.py
   ```

   It should print:

   ```json
   {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask", "permissionDecisionReason": "Cloud execution guard: `kubectl delete` changes cloud resources in staging."}}
   ```

3. Check that a read passes through:

   ```sh
   echo '{"tool_input":{"command":"kubectl get pods"}}' \
     | python3 ~/.claude/hooks/cloud_execution_guard.py
   ```

   It should print nothing.

4. Check the hook inside Claude Code. Start a new session and ask the agent to run `kubectl delete pod guard-test-not-real`.

   Claude Code should show the denial. If the command runs, the hook did not load. Run `/hooks` in Claude Code to see whether it is listed. If it is not, check that `~/.claude/hooks/cloud_execution_guard.py` exists and that `~/.claude/settings.json` is valid JSON with the `PreToolUse` entry from step 2 of Installation, then start a new session.

## How It Finds the Target

A change needs a target. Name it with the tool's flag or environment variable. For every tool except terraform, any named target without a production name counts as non-production, including names such as `default` and Azure subscription IDs.

| Tool | Flag | Environment variable |
|------|------|----------------------|
| aws | `--profile` | `AWS_PROFILE` |
| gcloud | `--project` | `CLOUDSDK_CORE_PROJECT` |
| az | `--subscription` | none |
| kubectl | `--context` | none |
| helm | `--kube-context` | none (the hook does not read `HELM_KUBECONTEXT`) |
| terraform, tofu | A folder or `-var-file` named for a non-production environment | `TF_WORKSPACE` |

A change counts as production when a word on the line has a production name as a separate part. Parts are split at anything that is not a letter and at CamelCase.

- Production names are prod, prd, production, live, preprod, pre-prod and dr.
- These count: `prod2`, `acme-prod`, `AcmeProd`, `app-prd` and `app-dr-sydney`.
- These do not: `acmeprod`, `prodsyd`, `product`, `acme-non-prod`, `AcmeNonProd` and `2dr5k`.

The check covers paths, labels, host names and the text of heredocs, so `kubectl apply -f k8s/live/app.yaml --context dev` is denied. Edit `PRODUCTION` in the script to match your naming.

A terraform folder or var file counts as a target only when its name marks it as non-production. Names such as dev, test, staging, uat and sandbox count. The target comes from names only. The hook does not read the state backend or the workspace that terraform has selected. Edit `NON_PRODUCTION` in the script to add your own.

## Limitations

This hook covers common scenarios and may not handle every possible edge case. Please test it with your own set of frequently used commands before adoption.

- A command can re-point a non-production name at production, such as `kubectl config set-context dev --cluster=prod-cluster`. Later commands that use that name are treated as non-production.
- It checks one shell command at a time, through the shell tool only. It does not check a script file, a task runner such as `make deploy`, a command run by another program, Claude Code's PowerShell tool or a cloud provider's MCP (Model Context Protocol) server.
- The approval prompt names only the target from the flag or variable. Other words, such as `kubectl --cluster`, can also decide where a command runs. Read the full command before you approve.
- In a `claude -p` run, nobody can answer an approval prompt, so a command that needs approval is denied. With `claude --bare`, the hook does not run.
- If the hook fails to start or to read its input, the command runs unchecked. This stops a broken hook from blocking every command.

For real protection, give agents their own identities with read-only access to cloud accounts.

## Tests

From the repository root:

```sh
python3 -m unittest discover -s 12-days-of-ai/cloud-execution-guard/tests
```

## License

MIT. See [LICENSE](../../LICENSE).

## Further Reading

- [Claude Code hooks documentation](https://code.claude.com/docs/en/hooks)
