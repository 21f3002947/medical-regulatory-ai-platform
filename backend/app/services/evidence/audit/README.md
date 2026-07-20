# Evidence Audit Service

Maintains evidence audit trail and compliance logs.

## Responsibilities

- Audit trail creation
- Change logging
- Access logging
- Compliance event tracking
- Immutability verification

## Key Operations

- `log_action()` - Log evidence action
- `log_access()` - Log evidence access
- `get_audit_trail()` - Retrieve audit trail
- `verify_immutability()` - Verify evidence immutability

## Dependencies

- Audit repository
- Governance service
