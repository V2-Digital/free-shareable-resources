# Refunds

## Purpose

Let merchants return money to customers for settled payments, with every refund recorded in the ledger.

## Requirements

### Requirement: Full refunds
A merchant SHALL be able to refund the full amount of a settled payment.

#### Scenario: Refund a settled payment in full
- **WHEN** a merchant refunds a settled payment of 5000 cents in full
- **THEN** the ledger records a 5000 cent credit to the customer
- **AND** the payment shows 0 cents refundable

### Requirement: Refunds only on settled payments
The system SHALL reject a refund for a payment that has not settled.

#### Scenario: Refund a pending payment
- **WHEN** a merchant requests a refund on a pending payment
- **THEN** the system rejects the request with a "payment not settled" error
- **AND** the ledger is unchanged
