"""Tests for cloud_execution_guard.py. Run from the repository root with:

    python3 -m unittest discover -s 12-days-of-ai/cloud-execution-guard/tests
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "cloud_execution_guard.py"
sys.path.insert(0, str(SCRIPT.parent))
import cloud_execution_guard as guard  # noqa: E402


def outcome(command, env=None):
    decision = guard.check_command(command, env or {})
    return decision[0] if decision else "pass"


class OutcomeTestCase(unittest.TestCase):
    def assertOutcome(self, expected, commands, env=None):
        for command in commands:
            with self.subTest(command=command):
                self.assertEqual(outcome(command, env), expected)


class Reads(OutcomeTestCase):
    def test_reads_pass_through(self):
        self.assertOutcome("pass", [
            "aws s3 ls", "aws ec2 describe-instances --profile prod", "aws logs tail /x",
            "aws dynamodb scan --table-name t", "aws s3 cp s3://b/x ./x",
            "aws --cli-read-timeout 5 ec2 describe-instances",
            "gcloud compute instances list", "gcloud storage ls", "gcloud logging read x",
            "gcloud config get-value project", "az vm list -g rg", "az vm list-sizes",
            "az group exists -n rg", "kubectl get pods", "kubectl api-versions",
            "kubectl rollout status deploy/x", "helm list", "helm pull chart",
            "terraform plan", "terraform state list", "tofu plan", "ls -la", "git status"])

    def test_help_version_and_dry_run_pass(self):
        self.assertOutcome("pass", [
            "kubectl delete --help", "aws ec2 help", "terraform -version",
            "kubectl apply -f x.yaml --dry-run=client", "helm upgrade app ./c --dry-run"])

    def test_secret_reads_ask(self):
        self.assertOutcome("ask", [
            "aws secretsmanager get-secret-value --secret-id x",
            "aws ssm get-parameter --name x --with-decryption", "aws ec2 get-password-data --instance-id i",
            "aws configure get aws_secret_access_key",
            "gcloud secrets versions access latest --secret x", "gcloud auth print-access-token",
            "az keyvault secret show --name x --vault-name v", "az storage account keys list -n s",
            "kubectl get secret db -o yaml", "kubectl get pods,secrets", "kubectl get Secret/db",
            "kubectl config view --raw", "helm get values app", "terraform output -raw x",
            "terraform state show aws_instance.web"])


class Changes(OutcomeTestCase):
    def test_named_non_production_target_asks(self):
        self.assertOutcome("ask", [
            "aws ec2 terminate-instances --instance-ids i-1 --profile dev",
            "kubectl delete pod web-1 --context staging", "kubectl --context=staging delete pod web-1",
            "helm upgrade app ./chart --kube-context staging",
            "gcloud compute instances delete vm1 --project app-test",
            "az vm delete -g rg -n vm1 --subscription sub-test",
            "kubectl apply -f deploy.yaml --context product-dev",
            "terraform -chdir=envs/dev apply", "kubectl delete secret db --context staging"])

    def test_production_target_is_denied(self):
        self.assertOutcome("deny", [
            "aws ec2 terminate-instances --instance-ids i-1 --profile prod-admin",
            "kubectl --context=au_prd delete pod web-1", "aws s3 rm s3://prod-logs/x --profile dev",
            "terraform -chdir=envs/prod apply", "az vm delete -g rg -n vm1 --subscription sub-live",
            "kubectl delete pod x --context prod2", "aws ec2 terminate-instances --profile prod01",
            "kubectl delete secret db --context prod",
            "az keyvault secret set --name x --value y --vault-name v --subscription prod"])

    def test_production_words_are_whole_words(self):
        self.assertOutcome("ask", [
            "kubectl delete pod olive --context staging", "kubectl delete pod x --context prodigy",
            "kubectl delete pod liveness --context staging"])
        self.assertOutcome("deny", ["kubectl delete pod x --context live-test",
                                    "kubectl delete pod x --context dr-test"])

    def test_change_without_a_target_is_denied(self):
        self.assertOutcome("deny", [
            "kubectl delete pod web-1", "terraform apply -auto-approve",
            "aws ec2 terminate-instances --instance-ids i-1", "terraform state rm aws_instance.web",
            "kubectl delete secret db"])

    def test_variable_targets_are_denied(self):
        self.assertOutcome("deny", [
            "aws ec2 terminate-instances --profile $PROFILE", "kubectl delete pod x --context ${CTX}",
            "kubectl delete pod x --context $(cat ctx)"])

    def test_target_from_the_environment(self):
        self.assertEqual(outcome("terraform apply", {"TF_WORKSPACE": "staging"}), "ask")
        self.assertEqual(outcome("terraform apply", {"TF_WORKSPACE": "prod"}), "deny")

    def test_an_aws_variable_is_not_a_kubernetes_target(self):
        self.assertEqual(outcome("kubectl delete pod web-1", {"AWS_PROFILE": "staging"}), "deny")
        self.assertEqual(
            outcome("kubectl delete pod web-1 --context staging", {"AWS_PROFILE": "prod"}), "ask")


class CommandShapes(OutcomeTestCase):
    def test_wrappers_and_inline_variables_are_seen(self):
        self.assertOutcome("deny", [
            "AWS_PROFILE=prod aws ec2 terminate-instances --instance-ids i-1",
            "sudo aws ec2 terminate-instances --instance-ids i-1",
            "sudo -u admin kubectl delete pod web-1", "env TF_WORKSPACE=prod terraform apply",
            "/usr/local/bin/kubectl delete pod web-1", "timeout 5 kubectl delete pod x",
            "nice -n 10 kubectl delete pod x", "! kubectl delete pod x",
            "echo x | xargs kubectl delete pod", "aws-vault exec prod -- aws s3 rm s3://b/x"])
        self.assertEqual(outcome("AWS_PROFILE=dev aws ec2 terminate-instances --instance-ids i-1"), "ask")

    def test_newlines_and_comments_split_commands(self):
        self.assertOutcome("deny", [
            "kubectl get pods\nkubectl delete ns x",
            "kubectl get pods # check\nkubectl delete pod x --context prod",
            "echo a #b\nkubectl delete pod x"])
        self.assertEqual(outcome('echo "a\nb" && kubectl get pods'), "pass")

    def test_compound_and_nested_commands(self):
        self.assertOutcome("deny", [
            "cd infra && terraform destroy", "for p in a b; do kubectl delete pod $p; done",
            "if true; then kubectl delete pod x; fi", "{ kubectl delete pod x; }",
            'bash -c "kubectl delete pod web-1"', "bash -lc 'kubectl delete pod x'",
            "eval 'kubectl delete pod x'", "find . -exec aws s3 rm {} \\;",
            'env -S "kubectl delete pod x"'])
        self.assertEqual(outcome("aws s3 ls; kubectl delete pod web-1 --context staging"), "ask")
        self.assertEqual(outcome('echo "a; b" && kubectl get pods'), "pass")

    def test_substitutions_are_checked_on_their_own(self):
        self.assertEqual(outcome("echo $(aws sts get-caller-identity)"), "pass")
        self.assertEqual(outcome('echo "$(date)" && aws s3 ls'), "pass")
        self.assertEqual(outcome("echo $(kubectl delete pod x)"), "deny")
        self.assertEqual(outcome("echo '$(kubectl delete pod x)'"), "pass")
        nested = "kubectl delete pod $(kubectl get pods -o name | head -1) --context dev"
        self.assertEqual(outcome(nested), "ask")

    def test_words_stay_whole(self):
        self.assertEqual(list(guard.simple_commands("aws s3 cp ./x s3://b/x --profile=dev")),
                         [["aws", "s3", "cp", "./x", "s3://b/x", "--profile=dev"]])
        self.assertEqual(outcome("aws s3 cp ./x s3://b/x --profile dev"), "ask")

    def test_unparsable_command_is_checked_line_by_line(self):
        self.assertEqual(outcome("kubectl get pod 'unbalanced"), "ask")
        self.assertEqual(outcome("kubectl delete pod 'unbalanced"), "deny")


class ReadmeExamples(OutcomeTestCase):
    def test_rule_table_examples(self):
        self.assertOutcome("pass", [
            "aws s3 ls", "gcloud compute instances list", "az vm list", "kubectl get pods"])
        self.assertOutcome("ask", [
            "aws secretsmanager get-secret-value --secret-id db",
            "gcloud secrets versions access latest --secret db",
            "az keyvault secret show --vault-name kv --name db", "kubectl get secret db",
            "aws ec2 stop-instances --instance-ids i-123 --profile staging",
            "gcloud compute instances delete vm-1 --project app-test",
            "terraform -chdir=envs/staging apply", "kubectl delete pod web-1 --context staging"])
        self.assertOutcome("deny", [
            "aws s3 rm s3://app-logs/x --profile prod",
            "az vm delete -g rg -n vm-1 --subscription sub-prod",
            "kubectl delete pod web-1 --context prod-melb",
            "aws ec2 terminate-instances --instance-ids i-123", "terraform apply",
            "kubectl delete pod web-1"])


H6_HEREDOCS = """kubectl apply -f - --context staging <<'EOF2'
note: it's new
EOF2
kubectl delete ns y --context prod
kubectl apply -f - --context staging <<'EOF2'
note: that's all
EOF2"""
COMMIT_MESSAGE = """git commit -m "$(cat <<'EOF'
Guard terraform apply in CI

terraform apply now needs a var file.
EOF
)\""""
COMMIT_APOSTROPHE = """git commit -m "$(cat <<'EOF'
Don't run kubectl from the Makefile
EOF
)\""""


class HostileShapes(OutcomeTestCase):
    """Shell shapes and tool flags that once let a change through or named the wrong target."""

    def test_production_changes_are_denied(self):
        self.assertOutcome("deny", [
            "kubectl exec -it db-0 --context prod -- psql -h localhost -c 'DROP TABLE users'",
            "helm upgrade --install app ./c --version 1.2.3 --kube-context prod",
            "aws s3 sync ./build s3://prod-site --delete --exclude '*.map'",
            "aws s3 cp ./build s3://prod-site --recursive --cache-control max-age=300",
            'aws s3 sync s3://staging-site s3://prod-site --exclude "*.tmp"',
            "aws s3 cp s3://staging-site/ s3://prod-site/ --recursive --acl bucket-owner-full-control",
            "aws s3 sync ./build \\\n  s3://prod-site --delete",
            "aws s3 sync s3://staging-site \\\n  s3://prod-site",
            "kubectl delete pod x --context prod --dry-run=false",
            "helm upgrade app ./c --kube-context prod --dry-run=false",
            "kubectl get pods # don't worry\nkubectl delete ns x --context prod\n# that's it",
            H6_HEREDOCS,
            "kubectl auth reconcile -f rbac.yaml --context prod",
            "gcloud --verbosity info compute instances delete vm1 --project prod",
            "timeout -s TERM 30 kubectl delete pod x --context prod",
            "xargs -d '\\n' kubectl delete pod --context prod",
            "watch 'kubectl delete pod x --context prod'",
            "function f { kubectl delete pod x --context prod; }",
            "kubectl delete pod help --context prod",
            "cd envs/prod && terraform -chdir=. apply",
            "terraform workspace select prod && terraform apply -var-file=dev.tfvars",
            "KUBECONFIG=~/.kube/prod-cluster kubectl delete pod x --context dev",
            "kubectl config delete-context prod",
            "terraform init -reconfigure -backend-config=prod.hcl && terraform apply -var-file=dev.tfvars",
            "kubectl config set-context dev --cluster=prod-cluster && kubectl delete ns x --context dev",
            "bash -c -- 'kubectl delete pod x --context prod'",
            "bash <<< 'kubectl delete pod x --context prod'",
            "kubectl run tmp --rm -it --image=postgres --context prod -- psql -h db -c 'TRUNCATE x'",
            "kubectl exec deploy/app --context prod -- ./migrate --dry-run",
            "source envs/prod.env && terraform apply -var-file=dev.tfvars",
            'TF_CLI_ARGS_apply="-var-file=prod.tfvars" terraform apply -var-file=dev.tfvars',
            "terraform apply -auto-approve # it's ok",
        ])
        self.assertEqual(outcome("k=kubectl; $k delete pod x --context staging"), "ask")

    def test_retargeting_in_the_line_or_working_folder_is_followed(self):
        dev = {"AWS_PROFILE": "dev"}
        self.assertEqual(outcome("export AWS_PROFILE=prod; aws s3 rm s3://b/x", dev), "deny")
        self.assertEqual(outcome("unset AWS_PROFILE; aws s3 rm s3://b/x", {"AWS_PROFILE": "dev"}), "deny")
        self.assertEqual(outcome("cd envs/prod && terraform apply", {"TF_WORKSPACE": "dev"}), "deny")
        decision = guard.check_command("terraform apply -var-file=dev.tfvars", {}, "/repo/envs/prod")
        self.assertEqual(decision[0], "deny")

    def test_weak_or_empty_targets_are_not_targets(self):
        self.assertOutcome("deny", [
            "kubectl delete pod x --context=", "kubectl delete pod x --context ''",
            "terraform -chdir=. apply", "terraform apply -var-file=common.tfvars"])
        self.assertEqual(outcome("az vm delete -g rg -n vm1", {"AZURE_SUBSCRIPTION_ID": "sub-dev"}), "deny")

    def test_state_changes_and_secret_reads_ask(self):
        self.assertOutcome("ask", [
            "terraform test -var-file=envs/dev.tfvars",
            "terraform init -migrate-state -var-file=envs/dev.tfvars",
            "kubectl config set-credentials u --token=x --context dev",
            "az storage account show-connection-string -n st",
            "aws secretsmanager batch-get-secret-value --secret-id-list a b",
            "terraform output db_password", "kubectl config view --raw=true",
            "aws lambda get-function --function-name f"])

    def test_no_false_positives(self):
        self.assertOutcome("pass", [
            COMMIT_MESSAGE, COMMIT_APOSTROPHE, "gcloud run services list --project app-dev",
            "gcloud deploy releases list", "kubectl --request-timeout 5s get pods",
            "aws s3 cp s3://b/x ./x --acl private", "aws sts get-caller-identity --version",
            "helm package ./c", "helm create mychart", "kubectl plugin list", "terraform get"])
        self.assertEqual(outcome("kubectl delete pod x \\\n  --context staging"), "ask")


class WrappersSecretsAndLocalCommands(OutcomeTestCase):
    """Wrappers and runners, secret reads, and local commands that must not be blocked."""

    def test_production_changes_are_denied(self):
        self.assertOutcome("deny", [
            "sudo -E aws s3 rm s3://prod-site --recursive",
            "sudo -n kubectl delete pod x --context prod",
            "sudo -k terraform destroy -auto-approve",
            "doas -n kubectl delete ns payments",
            "gcloud functions deploy get-users --runtime nodejs20 --trigger-http --project acme-prod",
            "gcloud functions delete get-users --project acme-prod",
            "gcloud compute instances delete login --zone x --project acme-prod",
            "gcloud app deploy app.yaml --version v2 --project acme-prod",
            "az postgres flexible-server upgrade -g rg -n db --version 16 --subscription sub-prod",
            "gtimeout 600 terraform apply -auto-approve",
            "caffeinate -i terraform apply -auto-approve",
            "timeout 2.5m kubectl delete ns x --context prod",
            "op run -- terraform apply -auto-approve",
            "doppler run -- kubectl delete pod x --context prod",
            "direnv exec . terraform apply",
            "uv run --env-file prod.env terraform apply",
            "find . -name '*.yaml' -execdir kubectl delete -f {} --context prod \\;",
            "dash -c 'kubectl delete pod x --context prod'",
            "watch -d kubectl delete pod x --context prod",
            "bash <<'EOF'\nkubectl delete pod x --context prod\nEOF",
            "echo $'can\\'t find pod' && kubectl delete pod x --context prod # it's stuck",
            "aws s3 rm s3://b/x --profile acme-$ENV",
            "AWS_PROFILE=$PROFILE aws s3 rm s3://b/x",
            "TF_WORKSPACE=$(cat .ws) terraform apply",
            "aws s3 rm s3://b/x >log --profile main-prod",
            "some-new-runner --flag kubectl delete pod x --context prod",
        ])
        self.assertEqual(guard.check_command("terraform apply -auto-approve", {},
                                             "/Users/alice/dev/acme-infra")[0], "deny")
        self.assertEqual(outcome("source .env && terraform apply", {"TF_WORKSPACE": "dev"}), "deny")

    def test_asks(self):
        self.assertOutcome("ask", [
            "az keyvault secret show --vault-name kv --name db --version abc123",
            "gcloud functions delete get-users --project app-dev",
            "aws redshift get-cluster-credentials --db-user u --cluster-identifier c",
            "aws cognito-identity get-credentials-for-identity --identity-id x",
            "aws appsync list-api-keys --api-id x",
            "aws ecs describe-task-definition --task-definition app",
            "gcloud redis instances get-auth-string cache --region x",
            "az search admin-key show --service-name s -g rg",
            "az signalr key list -n s -g rg",
            "az containerapp secret list -n app -g rg --show-values",
            "terraform workspace select staging",
            "bash -c \"$(cat <<'EOF'\nkubectl delete pod x --context prod\nEOF\n)\"",
        ])
        self.assertEqual(outcome("set -euo pipefail; aws s3 rm s3://b/x", {"AWS_PROFILE": "dev"}), "ask")
        decision = guard.check_command("aws-vault exec --duration=1h main-account -- aws s3 rm s3://b/x", {})
        self.assertEqual(decision[0], "ask")
        self.assertIn("main-account", decision[1])
        both = guard.check_command(
            "kubectl delete pod x --context dev && kubectl delete ns payments --context uat", {})
        self.assertIn("dev", both[1])
        self.assertIn("uat", both[1])

    def test_retargeting_terraform_is_a_change(self):
        self.assertOutcome("deny", ["terraform workspace select prod",
                                    "terraform init -reconfigure -backend-config=prod.hcl"])

    def test_no_false_positives(self):
        self.assertOutcome("pass", [
            "gcloud --version", "az --version", "terraform -version", "kubectl", "terraform",
            "gcloud compute instances describe start-server --zone x",
            "gcloud scheduler jobs describe export-daily --location x",
            "command -v kubectl", "command -v terraform >/dev/null || echo missing",
            "if ! command -v aws >/dev/null; then echo missing; fi",
            "aws --no-cli-pager s3 ls", "aws --no-cli-pager ec2 describe-instances",
            "aws --debug sts get-caller-identity", "kubectl --insecure-skip-tls-verify get pods",
            "helm --debug list", "helm plugin list", "helm dep update ./chart", "helm hist app",
            "kubectl kustomize overlays/dev", "kubectl completion zsh",
            "kubectl port-forward svc/web 8080:80", "kubectl config use-context dev",
            "az monitor log-analytics query -w ws --analytics-query 'x'", "az graph query -q 'x'",
            "aws eks update-kubeconfig --name dev-cluster --region ap-southeast-2",
            "aws cloudformation validate-template --template-body file://t.yaml",
            "cat <<EOF > runbook.md\nkubectl delete pod x\nEOF",
            "cat <<EOF > notes.md\nDon't run terraform apply here\nEOF",
            "echo kubectl delete pod x --context prod", "grep -r 'kubectl delete' docs/",
        ])


class FoldersEnvironmentAndParsing(OutcomeTestCase):
    """Working folders, subshells, environment tracking, heredoc bodies and parse edge cases."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = os.path.join(self.tmp.name, "dev", "acme-infra")
        os.makedirs(os.path.join(self.root, ".git"))
        os.makedirs(os.path.join(self.root, "modules"))

    def tearDown(self):
        self.tmp.cleanup()

    def at(self, command, cwd, env=None):
        decision = guard.check_command(command, env or {}, cwd)
        return decision[0] if decision else "pass"

    def test_folders_use_the_part_below_the_git_root(self):
        for command in (f"cd {self.root} && terraform apply -auto-approve", "cd . && terraform apply",
                        "cd modules && terraform apply", f"terraform -chdir={self.root} apply"):
            with self.subTest(command=command):
                self.assertEqual(self.at(command, self.root), "deny")

    def test_subshells_popd_and_cd_dash_do_not_leave_the_wrong_folder(self):
        for command in ("(cd ../dev && terraform plan); terraform apply -auto-approve",
                        "pushd ../dev && terraform plan && popd && terraform apply",
                        "cd ../dev && terraform plan; cd - && terraform apply"):
            with self.subTest(command=command):
                self.assertEqual(self.at(command, "/repo/envs/prod"), "deny")

    def test_shell_heredocs_behind_wrappers_are_checked(self):
        self.assertOutcome("deny", [
            "timeout 600 bash <<'EOF'\nterraform apply -auto-approve\nEOF",
            "sudo -u deploy bash <<'EOF'\nkubectl delete ns x --context prod\nEOF",
            "nice -n 10 bash -s <<'EOF'\nkubectl delete ns payments\nEOF",
            "bash <<'EOF'\n# don't run this on weekends\nkubectl delete ns x --context prod\nEOF",
        ])

    def test_unknown_gcloud_verbs_are_changes(self):
        self.assertOutcome("deny", [
            "gcloud run jobs execute get-orders --region x",
            "gcloud functions call get-users --data '{}'",
            "gcloud pubsub topics publish print-jobs --message hi",
            "gcloud scheduler jobs pause get-daily-report --location x",
            "gcloud storage cp list gs://acme-site/list",
        ])

    def test_targets_the_tool_will_really_use(self):
        self.assertEqual(outcome("AWS_PROFILE=staging; aws s3 rm s3://b/x"), "deny")
        self.assertEqual(outcome("(export AWS_PROFILE=staging); aws s3 rm s3://b/x"), "deny")
        keys = {"AWS_PROFILE": "dev", "AWS_ACCESS_KEY_ID": "x"}
        self.assertEqual(outcome("aws s3 rm s3://b/x", keys), "deny")
        vault = guard.check_command("aws-vault exec --duration 1h acme-main -- aws s3 rb s3://b", {})
        self.assertEqual(vault[0], "ask")
        self.assertIn("acme-main", vault[1])
        guard.check_command("aws-vault exec --debug", {})
        self.assertEqual(outcome("source .venv/bin/activate && AWS_PROFILE=dev aws s3 rm s3://b/x"), "ask")

    def test_production_words_anywhere_on_the_line(self):
        self.assertOutcome("deny", [
            "kubectl delete -f - --context staging <<EOF\nmetadata:\n  name: payments-prod\nEOF",
            "aws ec2 terminate-instances --instance-ids i-1 --profile AcmeProd",
            "kubectl delete pod x --context acmeProduction",
            "kubectl delete pod x --context $'prod'",
            "x=$((1<<2))\nkubectl delete ns x --context prod\n2",
        ])
        self.assertEqual(outcome("kubectl get --raw=/api/v1/namespaces/default/secrets"), "ask")

    def test_parse_edge_cases_finish_quickly(self):
        self.assertEqual(outcome("kubectl get pods \\"), "pass")
        start = time.monotonic()
        guard.check_command("kubectl get pods " + "x" * 20000 + " \\", {})
        self.assertLess(time.monotonic() - start, 2)

    def test_no_false_positives(self):
        self.assertOutcome("pass", [
            "aws s3 cp s3://b/x.json - --profile dev", "terraform -v", "tofu -v", "terraform -help",
            "terraform apply -help", "checkov -d infra/ --framework terraform --quiet",
            "pytest tests/ -k terraform -v", "asdf install terraform 1.6.0",
            "install -m 0755 kubectl /usr/local/bin/kubectl",
            "gcloud beta run services list --project app-dev",
            "az vm run-command list -g rg --vm-name v", "gcloud config set project acme-dev",
            "kubectl config set-context --current --namespace=payments", "kubectl describe secret db",
            "aws --endpoint-url=http://localhost:4566 s3 mb s3://test-bucket",
            "aws s3 rm s3://b/x --dryrun --profile dev",
        ])
        self.assertOutcome("ask", [
            "terraform workspace select -or-create dev",
            "terraform workspace select dev && terraform apply",
            "kubectl apply -f - <<EOF --context staging\nkind: ConfigMap\nEOF",
            "aws logs start-live-tail --log-group-identifiers g --profile dev",
            "kubectl delete pod web-6b7f9c-2dr5k --context staging",
        ])


class RedirectsRunnersAndUncertainState(OutcomeTestCase):
    """Redirects before shell heredocs, version-manager runners and state changes that may not run."""

    def test_production_changes_are_denied(self):
        self.assertOutcome("deny", [
            "bash 2>&1 <<'EOF'\nkubectl delete ns x --context prod\nEOF",
            "bash >log 2>&1 <<'EOF'\nterraform apply -auto-approve\nEOF",
            "timeout 600 bash &>log <<'EOF'\nkubectl delete ns x\nEOF",
            "mise exec -- terraform apply -auto-approve",
            "mise x -- kubectl delete ns x --context prod",
            "mise exec terraform@1.6 -- terraform destroy -auto-approve",
            "asdf exec terraform apply -auto-approve",
            "aws --no-cli-auto-prompt s3 rm s3://prod-orders/x --profile dev",
            "aws s3 --no-progress rm s3://prod-orders/x --profile dev",
            "(( n = 1 << 3 ))\nkubectl delete ns x --context prod",
            "aws s3 rm s3://b/x --endpoint-url https://acme-localstack-prod-proxy.example.com",
            "kubectl --context dev --context prod delete pod x",
            "kubectl delete pod x --context {dev,prod}",
            'bash -c "kubectl delete pod x --context $CTX"',
            "kubectl delete pod x --context eks-prd1",
        ])

    def test_state_changes_that_may_not_run_are_not_trusted(self):
        prod = {"AWS_PROFILE": "acme-prod"}
        for command in ('[ -z "$CI" ] && export AWS_PROFILE=dev; aws s3 rm s3://b/x',
                        "true | export AWS_PROFILE=dev; aws s3 rm s3://b/x",
                        "export AWS_PROFILE=dev &\naws s3 rm s3://b/x"):
            with self.subTest(command=command):
                self.assertEqual(outcome(command, prod), "deny")
        self.assertEqual(outcome("true && echo ok; export AWS_PROFILE=staging; aws s3 rm s3://b/x"), "ask")
        dev = {"AWS_PROFILE": "dev"}
        for command in ("env -u AWS_PROFILE aws s3 rm s3://b/x", "env -i aws s3 rm s3://b/x",
                        "assume acme-main && aws s3 rm s3://b/x"):
            with self.subTest(command=command):
                self.assertEqual(outcome(command, dev), "deny")

    def test_git_worktree_root_is_not_a_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            worktree = os.path.join(tmp, "wt", "dev-fix-123")
            os.makedirs(worktree)
            with open(os.path.join(worktree, ".git"), "w", encoding="utf-8") as handle:
                handle.write("gitdir: /elsewhere\n")
            decision = guard.check_command("terraform apply -auto-approve", {}, worktree)
            self.assertEqual(decision[0], "deny")

    def test_reads_secrets_and_local_commands(self):
        self.assertOutcome("ask", [
            "az appconfig kv list -n c --resolve-keyvault",
            "aws ec2 describe-instance-attribute --instance-id i --attribute userData",
            "kubectl delete pod web-6b7f9c-2prd5 --context staging",
        ])
        self.assertOutcome("pass", [
            "asdf install terraform 1.6.0", "aws --endpoint-url http://localhost:4566 s3 rm s3://b/x",
            "gcloud pubsub topics list-subscriptions t", "kubectl proxy",
        ])


class FifthReviewFindings(OutcomeTestCase):
    """Cases from the fifth review, of the code and README together."""

    def test_non_production_names_are_not_production(self):
        self.assertOutcome("ask", [
            "kubectl delete pod x --context acme-non-prod",
            "kubectl delete pod x --context AcmeNonProd",
            "kubectl delete pod x --context acme_non_prd"])
        self.assertOutcome("deny", [
            "kubectl delete pod x --context acme-prod",
            "kubectl delete pod x --context nonprod-live"])

    def test_variable_folders_are_not_targets(self):
        self.assertOutcome("deny", [
            "cd envs/${ENV:-dev} && terraform apply",
            "pushd envs/dev-$REGION && terraform apply",
            "cd envs/$(cat env) && terraform apply"])

    def test_upload_to_an_access_point_is_a_change(self):
        self.assertOutcome("ask", [
            "aws s3 cp s3://staging/a arn:aws:s3:ap-southeast-2:1:accesspoint/ap/a --profile staging"])
        self.assertOutcome("pass", [
            "aws s3 cp arn:aws:s3:ap-southeast-2:1:accesspoint/ap/a ./a"])

    def test_localstack_host_names_are_local(self):
        self.assertOutcome("pass", [
            "aws s3 rm s3://x --endpoint-url http://localhost.localstack.cloud:4566",
            "aws s3 rm s3://x --endpoint-url http://[::1]:4566"])

    def test_aws_keys_denial_points_to_the_profile_flag(self):
        decision = guard.check_command("aws s3 rm s3://x", {"AWS_ACCESS_KEY_ID": "x", "AWS_PROFILE": "dev"})
        self.assertEqual(decision[0], "deny")
        self.assertIn("--profile", decision[1])
        self.assertNotIn("AWS_PROFILE,", decision[1])


class Hook(unittest.TestCase):
    def run_hook(self, stdin):
        return subprocess.run([sys.executable, str(SCRIPT)], input=stdin, capture_output=True,
                              env={"PATH": "/usr/bin:/bin"}, check=False)

    def decision(self, command):
        out = self.run_hook(json.dumps({"tool_input": {"command": command}}).encode())
        return json.loads(out.stdout)["hookSpecificOutput"]

    def test_deny_and_ask_print_the_decision(self):
        deny = self.decision("kubectl delete pod web-1")
        self.assertEqual(deny["permissionDecision"], "deny")
        self.assertIn("does not have a target", deny["permissionDecisionReason"])
        self.assertTrue(deny["permissionDecisionReason"].startswith("Cloud execution guard: "))
        ask = self.decision("kubectl delete pod web-1 --context staging")
        self.assertEqual(ask["permissionDecision"], "ask")

    def test_pass_prints_nothing(self):
        out = self.run_hook(json.dumps({"tool_input": {"command": "aws s3 ls"}}).encode())
        self.assertEqual((out.returncode, out.stdout), (0, b""))

    def test_bad_input_does_not_block(self):
        for stdin in (b"not json", b"[]", b'{"tool_input": null}', b'{"tool_input": "x"}', b"\xff\xfe"):
            with self.subTest(stdin=stdin):
                out = self.run_hook(stdin)
                self.assertEqual((out.returncode, out.stdout), (1, b""))
                self.assertIn(b"could not read the hook input", out.stderr)

    def test_readme_shows_the_exact_output(self):
        readme = (SCRIPT.parent / "README.md").read_text(encoding="utf-8")
        for command in ("kubectl delete pod web-1", "kubectl delete pod web-1 --context staging"):
            with self.subTest(command=command):
                out = self.run_hook(json.dumps({"tool_input": {"command": command}}).encode())
                self.assertIn(out.stdout.decode().strip(), readme)

    def test_non_string_command_is_ignored(self):
        out = self.run_hook(b'{"tool_input": {"command": null}}')
        self.assertEqual((out.returncode, out.stdout), (0, b""))


if __name__ == "__main__":
    unittest.main()
