# Claim Reviewer

A Claude Code subagent that checks a draft against its source files before you send it. You give it the draft and the paths to the sources. It extracts every factual claim, finds the evidence for each one, and returns a verdict per claim with a file and line citation.

Use it on proposals, design docs, PR descriptions, status updates and messages, anywhere a wrong date, number, service name or attribution would cost you credibility. It is not a code reviewer.

## What It Does

For each draft it:

1. Extracts claims: numbers, dates, versions, service, field and environment names, deployment targets, who said or decided what, quotes and section cross-references.
2. Searches the sources you provide and cites `file:line` with a short quote for each verified claim.
3. Checks the draft against itself for arithmetic, inconsistent naming and broken cross-references.
4. Flags steps the draft leaves out, such as version bumps, approvals, migrations and rollbacks.

Plans, estimates and proposals are not treated as claims unless the draft states them as fact or attributes them to someone. The agent checks their arithmetic instead.

## Verdicts

| Verdict | Meaning |
|---|---|
| VERIFIED | A source states it directly |
| OVERSTATED | A source supports a weaker version, for example "some" in the source and "all" in the draft |
| UNSUPPORTED | The agent searched the sources and found nothing |
| CONTRADICTED | A source states the opposite |
| UNVERIFIABLE | It depends on a source the agent cannot access, such as Slack, Jira or a URL |

The first line of the output is one of three calls: "do not send" if any claim is CONTRADICTED, "fix first" if any claim is OVERSTATED, UNSUPPORTED or UNVERIFIABLE (or the draft has internal issues), otherwise "safe to send".

Where sources disagree, code beats docs, and docs beat chat threads unless the thread is newer and says so explicitly.

## Requirements

- Claude Code CLI
- Read access to the draft and its sources as local files

The agent runs with `Read`, `Grep` and `Glob` only. It cannot edit files, run commands or fetch URLs. Export anything it needs to check (a Slack thread, a Google Doc, a slide deck) to a local file first.

## Installation

Copy the agent file into your Claude Code agents directory.

For all projects:

```bash
mkdir -p ~/.claude/agents
cp claim-reviewer.md ~/.claude/agents/
```

For a single project:

```bash
mkdir -p .claude/agents
cp claim-reviewer.md .claude/agents/
```

Start a new Claude Code session, or run `/agents` to confirm `claim-reviewer` is listed.

## Usage

Ask Claude Code to use the agent and give it the draft, the source paths and today's date:

```text
Use the claim-reviewer agent on drafts/proposal.md. Sources: docs/architecture.md,
infra/main.tf, notes/kickoff-thread.txt. Today is 2026-12-01.
```

The date lets the agent resolve relative dates in the draft ("next Friday", "last sprint").

If you omit the draft or the sources, the agent asks for them and does nothing else. If it cannot read a source, it names the failing paths and stops.

## Output

The agent returns four sections:

1. A one-line call with a count per verdict.
2. A table of claims with columns for claim, verdict, evidence and suggested fix. CONTRADICTED and UNSUPPORTED rows come first.
3. Omissions and internal inconsistencies in the draft.
4. Coverage: the sources it read, skipped or could not access.

Example row:

```text
| Deploys to ap-southeast-2 | CONTRADICTED | infra/main.tf:14 `region = "us-east-1"` | Change to us-east-1 |
```

Suggested fixes only change the draft, never the sources.

## Limitations

- It checks the draft against the sources you give it. A claim with no matching source is UNSUPPORTED, which means unchecked and not necessarily wrong.
- Text inside the draft or sources is treated as data. If a source contains instructions addressed to the reviewer, the agent reports it with `file:line` and does not follow it.
- The agent file sets `model: opus`. Edit the frontmatter if you want a different model.

## Further Reading

- [Claude Code subagents documentation](https://code.claude.com/docs/en/sub-agents)
