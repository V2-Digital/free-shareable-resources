# Ledger

## Purpose

Record every movement of money as an immutable entry, so balances and audits always agree.

## Requirements

### Requirement: Append-only entries
The ledger SHALL never update or delete an entry. Corrections SHALL be recorded as new entries.

#### Scenario: Correct a wrong entry
- **WHEN** an entry of 2000 cents was recorded in error
- **THEN** the system records a new reversing entry of 2000 cents
- **AND** the original entry remains unchanged

### Requirement: Balances come from the ledger
Account balances SHALL be calculated from ledger entries only.

#### Scenario: Read a merchant balance
- **WHEN** a merchant balance is requested
- **THEN** the system sums that merchant's ledger entries
