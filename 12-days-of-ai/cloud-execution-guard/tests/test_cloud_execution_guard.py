"""Tests for cloud_execution_guard.py. Run from the repository root with:

    python3 -m unittest discover -s 12-days-of-ai/cloud-execution-guard/tests
"""
from __future__ import annotations

import json
import subprocess
import sys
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

    def test_unparsable_command_asks(self):
        self.assertEqual(outcome("kubectl delete pod 'unbalanced"), "ask")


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
