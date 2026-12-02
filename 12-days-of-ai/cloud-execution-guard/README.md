# Claude Code Cloud Execution Guard

A Claude Code hook that checks each shell command before the agent runs it and stops cloud changes you did not approve.

It checks `aws`, `gcloud`, `az`, `kubectl`, `helm`, `terraform` and `tofu`.

| Rule | Commands |
|------|----------|
| Passed Through | Read-only commands, such as `aws s3 ls`, `gcloud compute instances list`, `az vm list` or `kubectl get pods`. Your Claude Code permission settings decide. |
| Needs Approval | Reads that can print a secret, such as `aws secretsmanager get-secret-value --secret-id db`, `gcloud secrets versions access latest --secret db`, `az keyvault secret show --vault-name kv --name db` or `kubectl get secret db`. Changes to a named non-production target, such as `aws ec2 stop-instances --instance-ids i-123 --profile staging`, `gcloud compute instances delete vm-1 --project app-test`, `terraform -chdir=envs/staging apply` or `kubectl delete pod web-1 --context staging`. |
| Denied | Changes aimed at production, such as `aws s3 rm s3://app-logs/x --profile prod`, `az vm delete -g rg -n vm-1 --subscription sub-prod` or `kubectl delete pod web-1 --context prod-melb`. |
| Denied | Changes that do not have a target, such as `aws ec2 terminate-instances --instance-ids i-123`, `terraform apply` or `kubectl delete pod web-1`. |

The hook reads the command text. It never runs the command and makes no network call. It adds about 30 milliseconds to each shell command, almost all of it Python starting up.

## Requirements

- Claude Code
- Python 3.11 or later, standard library only
- macOS or Linux. Windows is untested.

## Install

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

3. Start a new Claude Code session. Claude Code loads hooks when a session starts.

## Check it works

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

   Claude Code should show the denial. If the command runs, the hook did not load. Run `/hooks` in Claude Code to see whether it is listed. If it is not, check that `~/.claude/hooks/cloud_execution_guard.py` exists and that `~/.claude/settings.json` is valid JSON with the `PreToolUse` entry from step 2 of Install, then start a new session.

## Name the target

A change asks for your approval only when it has a non-production target. Name the target with the tool's flag or environment variable.

| Tool | Flag | Environment variable |
|------|------|----------------------|
| aws | `--profile` | `AWS_PROFILE` |
| gcloud | `--project` | `CLOUDSDK_CORE_PROJECT` |
| az | `--subscription` | `AZURE_SUBSCRIPTION_ID` |
| kubectl | `--context` | none |
| helm | `--kube-context` | none |
| terraform, tofu | `-chdir`, `-var-file` | `TF_WORKSPACE` |

The hook uses the environment variables that were set when Claude Code started, and any `NAME=value` prefix on the command. Variables set later in the session, for example by an `export` command the agent runs, are not used.

A change counts as production when any word in the command contains prod, prd, production, live, preprod, pre-prod or dr, with no letter directly before or after. So `au_prod`, `prod2` and `envs/prod` are production, and `product-dev` and `olive` are not. This includes file paths, so `kubectl apply -f k8s/live/app.yaml --context dev` is denied. Edit `PRODUCTION` in the script to match your naming.

## Limits

The hook stops accidental changes. An agent that deliberately works around the hook, for example by putting the command in a script file, can still make the change.

- Production is detected by name only. A profile called `dev` that points at a production account is treated as non-production.
- The hook does not check cloud commands inside a script file, an alias, a shell function or a command run on another machine through `ssh`.
- It checks the shell tool only. Cloud changes made through other tools, such as a cloud provider's MCP (Model Context Protocol) server, are not checked.
- Other cloud tools, such as `pulumi`, `eksctl` or the AWS CDK, are not checked.
- If the hook input cannot be read, the command runs unchecked and the hook exits with an error. This keeps a broken hook from blocking every shell command.

For real protection, give agents their own identities with read-only access to cloud accounts.

## Tests

From the repository root:

```sh
python3 -m unittest discover -s 12-days-of-ai/cloud-execution-guard/tests
```

## License

MIT. See [LICENSE](../../LICENSE).
