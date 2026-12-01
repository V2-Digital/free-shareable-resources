# Privacy and risk

Source: [[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1|SOW]], [[03_processed/2026-10-28 Data and platform session|platform session]], [[03_processed/2026-11-11 Privacy questions with Helen Marsh (Teams chat)|chat with Helen]]

Related: [[Evaluation and guardrails]], [[Decisions and open items]].

## Approvals needed before the pilots

- A privacy impact assessment (PIA) and Responsible AI committee sign-off are required before either pilot starts. The committee meets monthly; the next meeting is 9 December 2026. Helen needed the PIA draft by 25 November to make that agenda. ([[03_processed/2026-11-11 Privacy questions with Helen Marsh (Teams chat)#Message 8, Helen Marsh|chat with Helen, message 8]])
- The SOW assumes Tallowood obtains these approvals before pilots start ([[03_processed/2026-09-22 Statement of work - Project Wayfinder Phase 1#Assumptions|SOW, Assumptions]]).

## Positions so far

- Names, phone numbers and email addresses must be removed before text goes to a model. Anything identifying someone on the life support register is sensitive health information and must also be protected. ([[03_processed/2026-11-11 Privacy questions with Helen Marsh (Teams chat)#Message 2, Helen Marsh|chat with Helen, message 2]]) Halyard plans a redaction step in Databricks before the model call (message 3).
- Addresses: Helen would rather full addresses are not sent. Not yet settled. ([[03_processed/2026-11-11 Privacy questions with Helen Marsh (Teams chat)#Message 4, Helen Marsh|chat with Helen, message 4]])
- Prompt log retention: 90 days in the draft PIA, likely to be shortened by the committee. ([[03_processed/2026-11-11 Privacy questions with Helen Marsh (Teams chat)#Message 6, Helen Marsh|chat with Helen, message 6]])
- Work order history: Maximo long descriptions used by the field assistant can contain customer names and addresses, and redaction is so far planned only for triage text (inferred, not raised in any source yet).
- Data residency: all customer data must stay in Australia ([[03_processed/2026-10-28 Data and platform session#Key points|platform session, Key points]]).

## Delivery risks

- P1 under-triage is the highest consequence failure. Mitigated by the rule layer, although in the first evaluation the rules caught neither P1 case the model missed. See [[Evaluation and guardrails]].
- A paraphrased safety procedure could cause injury, per Sione. Mitigated by verbatim quoting. See [[Field knowledge assistant]].
- The approval path runs close to the pilot dates: committee on 9 December, Christmas shutdown and change freeze from 21 December, pilots from 12 January (inferred from dates across sources).
