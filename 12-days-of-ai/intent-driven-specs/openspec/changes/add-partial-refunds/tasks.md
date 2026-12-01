# Tasks

## 1. Refunds
- [ ] 1.1 Accept a partial amount in `refund()`
- [ ] 1.2 Calculate the remaining refundable amount from ledger entries
- [ ] 1.3 Reject refunds above the remaining amount

## 2. Concurrency
- [ ] 2.1 Lock the payment while a refund is checked and written
- [ ] 2.2 Test two refunds requested at the same time

## 3. Wrap up
- [ ] 3.1 Update the spec delta if behaviour changed during the build
- [ ] 3.2 Run the lint, the tests and `openspec validate --strict`
