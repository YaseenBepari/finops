# Cloud FinOps Intelligence Platform — Architecture Reference

## Scope

This project is a modular Cloud FinOps platform designed for a hackathon demonstration. It currently provides a Phase 1 batch data layer and a Phase 2 mock frontend.

Out of scope for the current implementation:

- Authentication and authorization
- Scheduling and streaming
- Production deployment
- AI decisioning
- Real dashboard APIs

## System Architecture

```text
Billing CSV / Cloud API
        ↓
Connectors
        ↓
RawBillingRecord
        ↓
Transforms
        ↓
CostRecord (canonical FinOps schema)
        ↓
Validation
        ↓
PostgreSQL
        ↓
Future dashboard APIs
        ↓
React FinOps Dashboard
```

## Backend Architecture

```text
main.py
  └── FinOpsPipeline
        ├── ConnectorRegistry
        │     ├── AwsCurConnector
        │     └── CloudHealthConnector
        ├── CostNormalizer
        ├── CostRecordValidator
        └── PostgresRepository
```

### Responsibilities

| Layer | Responsibility | Must not own |
|---|---|---|
| Connectors | Read source records and preserve original payload/lineage. | Schema normalization, SQL, business validation. |
| Transforms | Clean, map, enrich, normalize, and validate. | File/API access and database access. |
| Storage | Run audit persistence, transactions, batch upserts, rejection persistence. | Provider mappings and UI logic. |
| Pipeline | Coordinate ETL lifecycle and aggregate outcomes. | Provider-specific logic, transformation rules, SQL. |
| Models | Typed data contracts shared across layers. | Infrastructure/business behavior. |

## Canonical Cost Model

`models/CostRecord` represents a normalized provider-neutral billing line item. Important dimensions include:

```text
provider
account_id
usage_date
service_name
resource_id
team_name
application_name
environment
usage_quantity
cost_amount
currency_code
cost_type
pricing_model
tags
deduplication_key
run_id
```

Dashboard analysis is supported through time, provider, team, application, service, and resource dimensions.

## PostgreSQL Model

```text
ingestion_runs (1) ────< cloud_cost_records (many)
                     
ingestion_runs (1) ────< rejected_billing_records (many)
```

`cloud_cost_records` is intentionally denormalized for simple dashboard aggregation. Team, application, environment, and provider fields are stored on the cost fact record rather than in separate master tables.

## Frontend Architecture

```text
frontend/src/
├── app/          Application providers and router
├── layouts/      Persistent app shell
├── pages/        Route-level page composition
├── components/   Shared UI, charts, navigation, and dashboard primitives
├── data/         Temporary mock data
├── types/        Frontend contracts
├── lib/          Formatters and utilities
└── styles/       Global Tailwind styles
```

## Dashboard Hierarchy

```text
Executive Overview
  → Team Explorer
    → Application Dashboard
      → Resource Explorer
        → Billing detail / optimization evidence

Optimization Center
  → Opportunity detail
    → Resource Explorer
```

## Frontend Page Roles

| Page | Primary question |
|---|---|
| Executive Overview | What are we spending and what changed? |
| Team Explorer | What does this department own and spend? |
| Application Dashboard | What drives this workload's cost and usage? |
| Resource Explorer | Is this resource justified, healthy, and efficient? |
| Optimization Center | Which evidence-backed actions reduce cost? |

## Future Integration Boundary

When dashboard APIs are introduced, replace only the mock-data layer:

```text
Current: pages/components → data/mock-finops.ts
Future:  pages/features → API query hooks → backend read APIs
```

The shared cards, chart components, layouts, route hierarchy, and visual design system should remain intact.
