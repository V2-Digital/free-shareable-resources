## ADDED Requirements

### Requirement: Partial refunds
A merchant SHALL be able to refund part of a settled payment.

#### Scenario: Refund less than the total
- **WHEN** a merchant refunds 2000 cents of a settled 5000 cent payment
- **THEN** the ledger records a 2000 cent credit to the customer
- **AND** the payment shows 3000 cents refundable

### Requirement: Refund limit
The system SHALL reject a refund that exceeds the remaining refundable amount.

#### Scenario: Refund more than what remains
- **WHEN** a payment has 3000 cents refundable
- **AND** the merchant requests a 4000 cent refund
- **THEN** the system rejects the request with a "refund exceeds refundable amount" error
- **AND** the ledger is unchanged
