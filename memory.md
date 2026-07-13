# Cloud FinOps Intelligence Platform — Project Memory

**Last Updated**: 2026-07-13  
**Current Phase**: Phase 2.6 Complete (Execution Flow and QA Strategy Designed)  
**Next Phase**: Phase 3 (FastAPI Backend Implementation)  

---

## Executive Summary

This is a hackathon-oriented Cloud FinOps Intelligence Platform that ingests cloud billing data, normalizes it into a canonical cost model, stores it in PostgreSQL, and presents it through an enterprise FinOps dashboard.

**Design Principle**: Clean module boundaries, demonstrable workflows, parallel development (frontend first, backend second).

**Completion Status**:
- ✅ Phase 1: ETL (Python)
- ✅ Phase 2.0: Frontend (React)
- ✅ Phase 2.1: API Contract Design
- ✅ Phase 2.2: PostgreSQL Database Design
- ✅ Phase 2.3: FastAPI Backend Architecture
- ✅ Phase 2.4: Repository Layer Query Design
- ⏳ Phase 3: Backend Implementation (NEXT)

---

## Phase 1 — Data Layer (ETL) ✅ COMPLETE

### Architecture

```
main.py
  ↓
pipeline.py (orchestration only)
  ↓
  ├─ connector_registry.select() → AWS_CUR | CLOUDHEALTH
  ├─ extract_raw_records() → list[dict]
  ├─ transform.normalize() → list[CostRecord]
  ├─ validate() → (valid[], rejected[])
  └─ storage.upsert_batch() → cloud_cost_records
```

### Modules Status

| Module | File(s) | Status | Purpose |
|---|---|---|---|
| **Models** | `models/*.py` | ✅ Complete | Canonical `CostRecord`, enums, validation DTOs |
| **Connectors** | `connectors/base.py`, `aws_cur.py`, `cloudhealth.py` | ✅ Complete | Pluggable connector registry |
| **Transforms** | `transforms/*.py` | ✅ Complete | Cleanup, normalization, mapping, standardization |
| **Storage** | `storage/repository.py`, `schema.sql` | ✅ Complete | PostgreSQL persistence, batch upsert |
| **Config** | `config/*.py` | ✅ Complete | Provider mappings, validation rules, settings |
| **Utils** | `utils/*.py` | ✅ Complete | Exceptions, logging, parsing helpers |
| **Pipeline** | `pipeline.py` | ✅ Complete | Orchestration (no business logic) |
| **CLI** | `main.py` | ✅ Complete | Argument parsing, execution summary |

### Supported Connectors

**Implemented**:
- ✅ AWS CUR (CSV export)
- ✅ CloudHealth (CSV export)

**Planned** (not yet implemented):
- Azure
- GCP
- Snowflake
- ServiceNow

### Database Schema (Phase 1 Output)

`storage/schema.sql` defines:

**Fact table**:
- `ingestion_runs` — Execution history (connector, record counts, status)
- `cloud_cost_records` — Normalized billing facts (denormalized hub)
- `rejected_billing_records` — Failed records (audit trail)

**Dimension tables** (Phase 2.2):
- `dim_teams`, `dim_business_units`, `dim_applications`, `dim_resources`, `dim_providers`, `dim_services`, `dim_regions`, `dim_environments`, `dim_currencies`

**Key features**:
- Deterministic `deduplication_key` for idempotent upserts
- Source lineage preserved (`ingestion_run_id`, `source_record_id`)
- JSONB columns for flexible metadata

---

## Phase 2.0 — Frontend UI Layer ✅ COMPLETE

### Stack

- React 18
- TypeScript
- Vite (build)
- Tailwind CSS (styling)
- shadcn/ui primitives
- React Router (navigation)
- Recharts (charting)
- Lucide Icons

### Implemented Pages & Components

| Page | Route | Status | Features |
|---|---|---|---|
| **Overview** | `/overview` | ✅ Complete | KPIs, trends, provider/team breakdowns, anomalies |
| **Teams** | `/teams/:teamId` | ✅ Complete | Team detail, cost trend, applications, resources |
| **Applications** | `/applications/:applicationId` | ✅ Complete | App detail, top resources, cost breakdown |
| **Resources** | `/resources/:resourceId` | ✅ Complete | Resource detail, cost history, billing evidence |
| **Optimization** | `/optimization` | ✅ Complete | Opportunity list, priority queue, ROI analysis |

### Reusable Components

| Component | Purpose |
|---|---|
| `MetricCard` | KPI display (value, trend, variance) |
| `TrendChart` | Time-series visualization (Recharts) |
| `BreakdownChart` | Pie/bar breakdown by dimension |
| `RankedTable` | Sortable, paginated result table |
| `GlobalFilterBar` | Date range, team, provider, service filters |
| `ResponsiveLayout` | Sidebar + navbar + content grid |

### Build Status

✅ Production build passes:
```bash
cd frontend
npm run build
```

**Note**: Non-blocking bundle-size warning (Recharts/icons substantial). Routes lazy-loaded.

### Data Layer (Phase 2.0)

Currently uses mock data (`frontend/src/data/mock-finops.ts`).

**Real API integration**: Planned for Phase 4 (after backend implementation).

---

## Phase 2.1 — API Contract Design ✅ COMPLETE

### Response Format

**Success (2xx)**:
```json
{
  "data": { /* domain-specific payload */ },
  "pagination": { "total_count": 42, "page": 1, "page_size": 20, ... },
  "meta": {
    "request_id": "req-abc-123",
    "data_freshness": "2026-07-13T14:23:45Z",
    "timestamp": "2026-07-13T14:24:00Z"
  }
}
```

**Error (4xx/5xx)**:
```json
{
  "error": {
    "code": "VALIDATION_ERROR|NOT_FOUND|INTERNAL_ERROR",
    "message": "Human-readable message",
    "details": { "field": "reason" },
    "request_id": "req-abc-123"
  }
}
```

### Global Filters (Query Parameters)

```
date_from              : ISO8601 date
date_to                : ISO8601 date
compare_from           : MoM/YoY comparison start
compare_to             : Comparison end
team_ids[]             : UUIDs
business_unit_ids[]    : UUIDs
application_ids[]      : UUIDs
resource_ids[]         : UUIDs
providers[]            : ['AWS', 'Azure', 'GCP']
services[]             : ['EC2', 'S3', 'RDS', ...]
regions[]              : ['us-east-1', 'eu-west-1', ...]
environments[]         : ['prod', 'staging', 'dev']
currency               : Currency code
cost_metric            : 'actual' | 'forecast' | 'budget'
```

### Endpoint Contract

#### Filter Metadata

```
GET /api/v1/filters
Response:
{
  "data": {
    "teams": [{ "id", "name", "monthly_cost_usd" }],
    "applications": [...],
    "providers": [...],
    "services": [...],
    "regions": [...],
    "environments": [...],
    "date_range": { "min_date", "max_date" }
  }
}
```

#### Executive Overview

```
GET /api/v1/overview?date_from=&date_to=&team_ids=...
Response:
{
  "data": {
    "current_month_cost": "1234.56",
    "previous_month_cost": "1100.00",
    "variance_pct": 12.2,
    "forecast_cost": "1345.67",
    "monthly_trend": [{ "month", "cost_usd" }],
    "provider_breakdown": [{ "provider", "cost_usd", "pct" }],
    "team_breakdown": [{ "team_id", "team_name", "cost_usd", "pct" }],
    "top_anomalies": [{ "id", "description", "impact_usd", "severity" }],
    "data_quality_score": 95.2
  }
}
```

#### Teams

```
GET /api/v1/teams?page=1&page_size=20&sort_by=cost&sort_order=desc
Response:
{
  "data": [
    {
      "team_id": "uuid",
      "team_name": "Backend Team",
      "business_unit": "Engineering",
      "monthly_cost_usd": "5432.10",
      "cost_trend_pct": -3.2,
      "resource_count": 24,
      "application_count": 3
    }
  ],
  "pagination": { ... }
}
```

```
GET /api/v1/teams/{team_id}/dashboard
Response:
{
  "data": {
    "team": { "id", "name", "owner_email", "cost_center" },
    "monthly_cost": "5432.10",
    "previous_month_cost": "5600.00",
    "variance_pct": -3.0,
    "cost_trend": [{ "month", "cost_usd" }],
    "applications": [{ "id", "name", "cost_usd" }],
    "provider_breakdown": [{ "provider", "cost_usd" }],
    "service_breakdown": [{ "service", "cost_usd" }],
    "top_resources": [{ "resource_id", "name", "cost_usd" }]
  }
}
```

#### Applications, Resources, Optimization, Forecasts, Anomalies

Similar structure (see full API contract in conversation history).

### Key Rules

✅ All responses include `request_id` for tracing  
✅ List endpoints include `pagination` metadata  
✅ Analytical endpoints return pre-aggregated data, never raw billing rows  
✅ Server-side sorting, filtering, pagination required  
✅ Money as decimal strings (never floats)  
✅ Error responses always include `request_id`  

---

## Phase 2.2 — PostgreSQL Database Design ✅ COMPLETE

### Design Principles

1. **Denormalization-first**: Pre-aggregated tables for dashboard speed (100x faster)
2. **Composite indexes**: On common query patterns (team_id + month, resource_id + date)
3. **JSONB for metadata**: Flexible attributes without schema changes
4. **Deterministic deduplication**: Idempotent upserts via hash key
5. **Lineage tracking**: Source system and ingestion run preserved
6. **Soft deletes**: `is_deleted` flag for audit trail

### Fact Tables

#### `ingestion_runs`
```
id (UUID PK)
connector_type (AWS_CUR | CLOUDHEALTH | AZURE | GCP)
execution_start, execution_end (datetime)
record_count_attempted, record_count_succeeded, record_count_failed (int)
status (RUNNING | SUCCESS | PARTIAL | FAILED)
error_summary (text)
created_at (datetime)
```

#### `cloud_cost_records` (Denormalized Hub)
```
id (UUID PK)
ingestion_run_id (UUID FK)
source_system (string)
source_record_id (string, original provider ID)
deduplication_key (string, deterministic hash for upsert)

Organizational:
  business_unit_id, team_id, application_id (UUID FKs)

Cloud:
  provider_id, service_id, region_id, environment_id, resource_id (UUID FKs)

Billing:
  billing_period_start, billing_period_end (date)
  cost_usd (decimal)
  cost_original_currency, cost_original_amount (string, decimal)
  usage_quantity, usage_unit (decimal, string)
  discount_amount_usd (decimal)

Metadata:
  tags (JSONB)
  source_lineage (JSONB)

Audit:
  ingested_at, updated_at (datetime)

Index: (ingestion_run_id, deduplication_key)
Index: (team_id, billing_period_start, provider_id, service_id)
```

#### `rejected_billing_records`
```
id (UUID PK)
ingestion_run_id (UUID FK)
source_system, source_record_id (string)
raw_data (JSONB)
rejection_reason (text)
rejected_at (datetime)

Index: (ingestion_run_id, rejected_at)
```

### Dimension Tables

| Table | Columns | Index |
|---|---|---|
| `dim_teams` | id, team_code, team_name, business_unit_id, owner_email, cost_center, is_active | (business_unit_id, is_active) |
| `dim_business_units` | id, business_unit_code, business_unit_name, owner_email, is_active | (business_unit_code) |
| `dim_applications` | id, application_code, application_name, team_id, business_unit_id, owner_email, is_active | (team_id, is_active) |
| `dim_resources` | id, resource_identifier, resource_name, resource_type, provider_id, service_id, region_id, team_id, application_id, environment_id, status, last_seen_at, last_seen_cost_usd, is_deleted | (resource_name GIN trigram), (provider_id, service_id, region_id, team_id) |
| `dim_providers` | id, provider_code (AWS/AZURE/GCP), provider_name | (provider_code) |
| `dim_services` | id, service_code (EC2/S3/RDS), service_name, provider_id | (provider_id, service_code) |
| `dim_regions` | id, region_code (us-east-1), region_name, provider_id | (provider_id, region_code) |
| `dim_environments` | id, environment_code (prod/staging/dev), environment_name | (environment_code) |
| `dim_currencies` | id, currency_code (USD/EUR), currency_name | (currency_code) |

### Aggregate Tables (For Dashboard Performance)

#### `agg_daily_cost` (~365 rows/year per dimension)
```
id (UUID PK)
cost_date (date)
team_id, application_id, provider_id, service_id, resource_id (UUID FKs)
environment_id, region_id, business_unit_id (UUID FKs)
cost_usd, cost_original_amount (decimal)
usage_quantity, discount_amount_usd (decimal)
record_count (int)
computed_at (datetime)

Index: (team_id, cost_date, provider_id, service_id)
Index: (cost_date, provider_id, service_id)
Index: (resource_id, cost_date)
```

#### `agg_monthly_cost` (~12 rows/year per dimension)
```
id (UUID PK)
month_start_date (date)
team_id, application_id, provider_id, service_id, environment_id, region_id, business_unit_id (UUID FKs)
cost_usd, cost_original_amount (decimal)
usage_quantity, discount_amount_usd (decimal)
record_count (int)
computed_at (datetime)

Index: (month_start_date, team_id, provider_id, service_id)
Index: (team_id, month_start_date)
```

#### `agg_resource_monthly`, `agg_service_monthly`, `agg_business_unit_monthly`

Similar structure, resource/service/business_unit grouping.

### Derived Tables (For Intelligence)

#### `forecast_costs`
```
id, forecast_date, team_id, provider_id, service_id
forecast_amount_usd, forecast_method (LINEAR_REGRESSION, EXPONENTIAL_SMOOTHING, ARIMA)
confidence_lower_bound_usd, confidence_upper_bound_usd
history_months_used, generated_at, valid_until

Index: (team_id, forecast_date)
```

#### `anomalies`
```
id, anomaly_date, team_id, application_id, resource_id
anomaly_type (SPIKE, DROP, TREND_CHANGE, OUTLIER)
baseline_cost_usd, actual_cost_usd, variance_pct
severity (LOW, MEDIUM, HIGH)
description (text)
evidence (JSONB)
detected_at, acknowledged_at, root_cause

Index: (acknowledged_at, anomaly_date, team_id, severity)
```

#### `optimization_opportunities`
```
id, opportunity_type (UNUSED_RESOURCE, OVERSIZED_INSTANCE, RESERVED_INSTANCE_GAP, COMMITMENT_DISCOUNT_AVAILABLE)
team_id, resource_id, service_id
current_monthly_cost_usd, estimated_savings_monthly_usd, savings_confidence_pct
evidence (JSONB), recommendation (text), action_link (string)
priority (LOW, MEDIUM, HIGH)
detected_at, implemented_at, actual_savings_usd

Index: (implemented_at, opportunity_type, team_id, priority, detected_at)
```

#### `budget_targets`
```
id, month_start_date, team_id, business_unit_id
budget_amount_usd, alerting_threshold_pct
set_by (email), set_at, updated_at

Index: (team_id, month_start_date)
```

---

## Phase 2.3 — FastAPI Backend Architecture ✅ COMPLETE

### Design Principles

1. **Layered separation**: Routes → Services → Repositories → Database
2. **Dependency injection**: FastAPI's `Depends()` throughout
3. **Type safety**: Pydantic + SQLAlchemy + Python type hints
4. **Database abstraction**: Repositories isolate SQL, services never touch ORM
5. **Single responsibility**: Each module has one job
6. **Observability**: Structured JSON logging with request correlation IDs
7. **Error handling**: Consistent exception mapping to HTTP
8. **Configuration**: Environment-driven, no hardcoded values

### Folder Structure

```
backend/
├── app/
│   ├── main.py                          # FastAPI app factory, middleware, lifecycle
│   ├── config/
│   │   ├── settings.py                  # Pydantic BaseSettings (DATABASE_URL, LOG_LEVEL, etc.)
│   │   ├── logging.py                   # Structured JSON logging setup
│   │   └── constants.py                 # Enums, defaults, magic numbers
│   ├── database/
│   │   ├── connection.py                # SQLAlchemy engine, session factory, request-scoped sessions
│   │   └── models.py                    # ORM model classes (one per PostgreSQL table)
│   ├── schemas/
│   │   ├── base.py                      # BaseResponse envelope, ResponseMeta
│   │   ├── pagination.py                # PaginationParams, PaginationMeta
│   │   ├── filters.py                   # GlobalFilters request model
│   │   ├── cost.py, team.py, ...        # Domain-specific response DTOs
│   │   └── error.py                     # ErrorDetail, ErrorResponse
│   ├── repositories/
│   │   ├── base.py                      # Abstract BaseRepository interface
│   │   ├── filter_repository.py         # FilterRepository (GET /filters queries)
│   │   ├── cost_repository.py           # CostRepository (cost aggregates, trends)
│   │   ├── team_repository.py           # TeamRepository (team queries)
│   │   ├── application_repository.py    # ApplicationRepository
│   │   ├── resource_repository.py       # ResourceRepository
│   │   ├── optimization_repository.py   # OptimizationRepository
│   │   ├── forecast_repository.py       # ForecastRepository
│   │   ├── anomaly_repository.py        # AnomalyRepository
│   │   ├── business_unit_repository.py  # BusinessUnitRepository
│   │   └── budget_repository.py         # BudgetRepository
│   ├── services/
│   │   ├── base_service.py              # BaseService (shared logic: variance, pagination, formatting)
│   │   ├── filter_service.py            # FilterService (orchestrates GET /filters)
│   │   ├── overview_service.py          # OverviewService (orchestrates GET /overview)
│   │   ├── team_service.py              # TeamService (orchestrates /teams/* endpoints)
│   │   ├── application_service.py       # ApplicationService
│   │   ├── resource_service.py          # ResourceService
│   │   ├── optimization_service.py      # OptimizationService
│   │   ├── forecast_service.py          # ForecastService
│   │   └── anomaly_service.py           # AnomalyService
│   ├── routes/
│   │   ├── api.py                       # Router registration, /api/v1 prefix
│   │   ├── filters.py                   # GET /api/v1/filters route handler
│   │   ├── overview.py                  # GET /api/v1/overview route handler
│   │   ├── teams.py                     # GET /api/v1/teams, /teams/{id}/* handlers
│   │   ├── applications.py              # GET /api/v1/applications/* handlers
│   │   ├── resources.py                 # GET /api/v1/resources/* handlers
│   │   ├── optimization.py              # GET /api/v1/optimization/* handlers
│   │   ├── forecasts.py                 # GET /api/v1/forecasts/* handlers
│   │   └── anomalies.py                 # GET /api/v1/anomalies/* handlers
│   ├── utils/
│   │   ├── exceptions.py                # Custom exception hierarchy (FinOpsException, etc.)
│   │   ├── decorators.py                # Reusable decorators (@log_execution, etc.)
│   │   ├── validators.py                # Pydantic field validators
│   │   ├── formatters.py                # Output formatting (money, date, percentage)
│   │   ├── query_builders.py            # Centralized WHERE/ORDER BY construction
│   │   └── context.py                   # Request context (correlation IDs)
│   └── middleware/
│       ├── logging.py                   # Request/response logging middleware (structured JSON)
│       ├── error_handler.py             # Global exception handler
│       └── timing.py                    # Response time tracking middleware
├── tests/
│   ├── conftest.py                      # pytest fixtures, mock DB session
│   ├── unit/                            # Unit tests (mock repositories, mock services)
│   └── integration/                     # Integration tests (in-memory DB, full endpoints)
├── requirements.txt                     # Python dependencies
├── .env.example                         # Example environment variables
└── README.md
```

### Layer Execution Flow

```
HTTP Request
  ↓
LoggingMiddleware (parse X-Request-ID, create RequestContext)
  ↓
TimingMiddleware (record start time)
  ↓
Route Handler
  - Parse path/query parameters
  - Pydantic validates types (422 if invalid)
  - Create GlobalFilters
  ↓
Dependency Injection
  - get_db_session() → SQLAlchemy Session
  - RepositoryClass(session) → repository
  - ServiceClass(repository) → service
  ↓
Service Method
  - Call repository.query_method(filters, pagination)
  - Repository executes one SQL query
  - Service maps ORM objects to DTOs
  - Service calculates derived fields
  ↓
Route Handler
  - Wrap response in BaseResponse envelope
  - Add meta (request_id, timestamp)
  ↓
FastAPI JSON encoding (Pydantic serializes)
  ↓
TimingMiddleware (calculate duration, log if > 1s)
  ↓
LoggingMiddleware (log exit, cleanup RequestContext)
  ↓
HTTP Response
```

### Key Architectural Patterns

**Dependency Injection Example**:
```python
def get_db_session() → Generator[Session]:
    session = SessionLocal()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

def get_team_service(
    session: Session = Depends(get_db_session),
    cost_repo: CostRepository = Depends(get_cost_repository)
) → TeamService:
    return TeamService(cost_repo)

@router.get("/teams/{team_id}/dashboard")
async def get_team_dashboard(
    team_id: UUID,
    service: TeamService = Depends(get_team_service)
) → BaseResponse[TeamDashboard]:
    result = await service.get_team_dashboard(team_id)
    return wrap_response(result)
```

**Repository Pattern Example**:
```python
class CostRepository(BaseRepository):
    def get_monthly_total(self, filters: GlobalFilters) → Decimal:
        query = self.session.query(func.sum(AggMonthlyCost.cost_usd))
        query = self._apply_global_filters(query, filters, AggMonthlyCost.cost_date)
        query = query.filter(
            AggMonthlyCost.month_start_date == DATE_TRUNC('month', NOW())
        )
        return query.scalar() or Decimal(0)
```

**Error Handling Example**:
```python
@app.exception_handler(FinOpsException)
async def finops_exception_handler(request: Request, exc: FinOpsException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.error_code,
                "message": exc.message,
                "details": exc.details,
                "request_id": request.scope.get("request_id")
            }
        }
    )
```

### Best Practices

✅ One SQL query per repository method (no N+1)  
✅ Use LEFT JOIN to aggregates, not facts  
✅ GROUP BY SUM for computed fields  
✅ Pagination and sorting in SQL (not Python)  
✅ Services never touch ORM  
✅ Routes never touch repositories  
✅ Dependency injection everywhere  
✅ Structured logging with request_id  
✅ Type hints throughout  
✅ Pydantic validation at HTTP boundary  

---

## Phase 2.4 — Repository Layer Query Design ✅ COMPLETE

### Query Patterns by Repository

#### FilterRepository
- `get_distinct_teams(filters)` → LEFT JOIN agg_daily_cost, GROUP BY team, ORDER BY cost DESC
- `get_distinct_applications(filters)` → Same pattern for apps
- `get_distinct_providers(filters)` → Same pattern for providers
- `get_date_range()` → SELECT MIN/MAX cost_date

Index: `agg_daily_cost(cost_date, team_id, application_id, provider_id, service_id)`

#### CostRepository
- `get_monthly_total(filters)` → SUM(cost_usd) WHERE month = current
- `get_previous_month_total(filters)` → SUM(cost_usd) WHERE month = previous
- `get_monthly_cost_trend(filters, limit=12)` → SUM(cost) GROUP BY month ORDER BY month ASC LIMIT 12
- `get_cost_by_provider_breakdown(filters)` → SELECT provider, SUM(cost) GROUP BY provider ORDER BY cost DESC
- `get_team_cost_trend(team_id, filters)` → SUM(cost) GROUP BY month with LAG() for variance

Index: `agg_monthly_cost(month_start_date, team_id, provider_id, service_id)`

#### TeamRepository
- `list_teams(business_unit_id, pagination, filters)` → SELECT teams + SUM(cost) GROUP BY with pagination
- `get_team_detail(team_id)` → SELECT * FROM dim_teams LEFT JOIN business_unit
- `get_team_cost_trend(team_id, filters)` → GROUP BY month with variance
- `get_team_provider_breakdown(team_id, filters)` → SELECT provider, SUM(cost)
- `get_team_applications(team_id, filters, pagination)` → SELECT apps + SUM(cost) with pagination

#### ApplicationRepository
- `get_application_detail(application_id)` → SELECT * LEFT JOIN teams
- `get_application_resources(application_id, filters, pagination)` → SELECT resources + SUM(cost)
- `get_application_cost_trend(application_id, filters)` → SUM(cost) GROUP BY month
- `get_application_provider_breakdown(application_id, filters)` → SELECT provider, SUM(cost)

#### ResourceRepository
- `search_resources(query, filters, pagination, sort)` → WHERE name ILIKE '%query%' + filters, GROUP BY, paginate
- `get_resource_detail(resource_id)` → SELECT * LEFT JOIN teams, apps, providers
- `get_resource_monthly_costs(resource_id, filters)` → SELECT month, cost from agg_resource_monthly
- `get_resource_billing_details(resource_id, filters, pagination)` → SELECT * from cloud_cost_records (audit trail)

Index: `dim_resources(resource_name)` GIN trigram for ILIKE

#### OptimizationRepository
- `get_optimization_summary()` → SUM(savings), COUNT(*) WHERE implemented_at IS NULL
- `list_opportunities(filters, pagination, sort)` → SELECT opportunities LEFT JOIN dimensions
- `get_opportunity_detail(opportunity_id)` → SELECT * LEFT JOIN all dimensions
- `get_opportunities_by_category()` → SELECT type, COUNT(*), SUM(savings) GROUP BY type

#### ForecastRepository
- `get_forecast_for_team(team_id, filters)` → SELECT * from forecast_costs; blend with actuals
- `get_latest_forecast(team_id)` → SELECT * WHERE forecast_date = MAX(forecast_date)

#### AnomalyRepository
- `get_anomaly_summary()` → COUNT(*), COUNT(*) WHERE severity='HIGH'
- `list_anomalies(filters, pagination, sort)` → SELECT anomalies LEFT JOIN dimensions
- `get_anomaly_detail(anomaly_id)` → SELECT * LEFT JOIN all dimensions
- `get_anomaly_trend(anomaly_id, filters)` → SELECT date, cost, baseline from agg_daily_cost

### N+1 Prevention Pattern

**BAD** (N+1 queries):
```python
teams = session.query(DimTeam).all()
for team in teams:
    team.cost = repo.get_team_monthly_cost(team.id)  # N queries!
```

**GOOD** (single query):
```python
query = session.query(DimTeam, func.sum(AggMonthlyCost.cost_usd))
    .outerjoin(AggMonthlyCost, and_(
        DimTeam.id == AggMonthlyCost.team_id,
        month_start_date == current_month
    ))
    .group_by(DimTeam.id)
results = [(team, cost) for team, cost in query]
```

### Global Filter Pattern

Every repository method receives `GlobalFilters` and applies:

```python
def _apply_global_filters(self, query, filters: GlobalFilters, date_column):
    conditions = []
    if filters.date_from:
        conditions.append(date_column >= filters.date_from)
    if filters.date_to:
        conditions.append(date_column <= filters.date_to)
    if filters.team_ids:
        conditions.append(table.team_id.in_(filters.team_ids))
    # ... repeat for all dimensions
    return query.filter(and_(*conditions))
```

**Centralize in `utils/query_builders.py`** for reuse across all repositories.

---

## Phase 2.5 — FastAPI Execution Flow Architecture ✅ COMPLETE

The complete request-to-response execution flow is finalized. No FastAPI implementation has been written yet.

### Layer Flow

```text
React Dashboard
  ↓
Frontend API Client
  ↓
REST API Route
  ↓
Pydantic Validation + Dependency Injection
  ↓
Service Layer
  ↓
Repository Layer
  ↓
PostgreSQL Aggregate / Dimension / Fact Tables
  ↓
Repository Result
  ↓
Service Response DTO
  ↓
Standard API Envelope
  ↓
React Query / Dashboard Component
```

### Layer Responsibilities

| Layer | Owns | Must not own |
|---|---|---|
| React | UI state, URL filters, API invocation, chart/table rendering, loading/error states. | Financial aggregation, SQL, business rules. |
| Route | HTTP path/method, typed parameter parsing, dependency injection, service invocation. | SQL, ORM access, business calculation. |
| Schemas | Request/response validation and serialization. | Database access or business orchestration. |
| Service | Business composition, variance, budget status, forecast/actual composition, DTO construction. | SQL/ORM queries or HTTP response handling. |
| Repository | SQL, filtering, aggregation, joins, SQL sorting, SQL pagination. | HTTP behavior, response formatting, business labels. |
| PostgreSQL | Curated facts, dimensions, aggregates, forecasts, anomalies, opportunities, budgets. | UI/API semantics. |
| Middleware | Request ID, timing, structured logging, centralized exception mapping. | Domain business rules. |

### Critical Rules

```text
Routes never query repositories directly.
Services never access ORM models directly.
Repositories never return HTTP responses.
React never calculates backend financial aggregates.
```

### API Request Lifecycle

```text
HTTP request
  ↓
Logging middleware creates or reads X-Request-ID
  ↓
Timing middleware records start time
  ↓
Route parses request and Pydantic validates filters
  ↓
FastAPI dependency injection creates request-scoped DB session, repositories, and service
  ↓
Service invokes repository methods and applies business rules
  ↓
Route returns BaseResponse DTO
  ↓
FastAPI serializes JSON
  ↓
Timing/logging middleware records status and duration
  ↓
HTTP response with request ID and data freshness metadata
```

### Error Flow

```text
Validation/service/repository failure
  ↓
Typed domain exception
  ↓
Centralized FastAPI exception handler
  ↓
Structured log with request_id
  ↓
Standard JSON error envelope
  ↓
React error state
```

Error envelope:

```json
{
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "The requested resource does not exist or is unavailable.",
    "details": {},
    "request_id": "req-abc-123"
  }
}
```

### Read Model Strategy

- Dashboard endpoints use aggregate tables (`agg_daily_cost`, `agg_monthly_cost`, and related aggregates).
- Detailed billing evidence uses `cloud_cost_records` only when users drill down.
- Repositories apply all filtering, grouping, sorting, and pagination in SQL.
- Responses include `request_id`, `data_freshness`, and applicable `filters_applied` metadata.

---

## Phase 2.6 — FastAPI QA and Testing Strategy ✅ COMPLETE

The complete backend test strategy is finalized. Test code has not been written yet.

### Test Pyramid

```text
Performance Tests
  ↑
Integration / API Tests
  ↑
Repository Query Tests
  ↑
Service / Unit Tests
  ↑
Schema / Validator Tests
```

### Test Layers

| Test type | Scope | Database requirement |
|---|---|---|
| Unit tests | Services, utility functions, Pydantic validation, DTO mapping. | No; mock repositories. |
| Repository tests | SQL aggregation, global filters, joins, sort, pagination, N+1 prevention. | Dedicated PostgreSQL test database. |
| API tests | Route contracts, query validation, response envelopes, middleware behavior. | Mock services or test DB. |
| Integration tests | Full FastAPI route → service → repository → PostgreSQL flow. | Dedicated PostgreSQL test database. |
| Performance tests | p95 response times, query plans, load, connection-pool behavior. | PostgreSQL with representative data. |

### Mandatory Test Rules

- Use PostgreSQL for repository and integration testing; do not rely on SQLite because PostgreSQL behavior differs for JSONB, UUIDs, window functions, date functions, indexes, and query plans.
- Use deterministic fixtures for multi-provider, team, application, resource, budget, forecast, anomaly, optimization, and invalid-data scenarios.
- Mock repositories in service unit tests.
- Measure and prevent N+1 query patterns.
- Verify money remains decimal strings in API responses.
- Verify every analytical response includes `request_id` and `data_freshness`.
- Verify all list endpoints apply filtering, sorting, and pagination in SQL.

### API Test Coverage

Tests are required for:

```text
GET /api/v1/filters
GET /api/v1/overview
GET /api/v1/teams
GET /api/v1/teams/{team_id}/dashboard
GET /api/v1/teams/{team_id}/costs
GET /api/v1/applications
GET /api/v1/applications/{application_id}/dashboard
GET /api/v1/resources
GET /api/v1/resources/{resource_id}
GET /api/v1/resources/{resource_id}/billing-details
GET /api/v1/optimization/summary
GET /api/v1/optimization/opportunities
GET /api/v1/optimization/opportunities/{opportunity_id}
GET /api/v1/forecasts/cost
GET /api/v1/anomalies
GET /api/v1/anomalies/{anomaly_id}
```

### Required Error and Validation Coverage

```text
Invalid date ranges
Invalid UUIDs/providers/environments/currencies
Invalid pagination and sort fields
Missing entity (404)
Insufficient forecast history
Data not ready
Database failure and timeout
Standard error envelope
No stack trace, SQL, credentials, or sensitive payload leakage
```

### Initial Performance Targets

| Endpoint class | Target p95 |
|---|---:|
| Filter metadata | Under 300 ms |
| Executive/team/application dashboard | Under 800 ms |
| Resource detail | Under 700 ms |
| Paginated list | Under 500 ms |
| Billing detail | Under 1,000 ms |

---

## UX/Product Design ✅ COMPLETE

### Product Hierarchy

```
Overview (Executive Dashboard)
  → Team Explorer (Department Allocation)
    → Application Dashboard (Workload Cost)
      → Resource Explorer (Asset Justification)
        → Billing Evidence (Audit Trail)

Optimization Center (Work Queue)
  → Opportunity Detail (ROI Analysis)
    → Resource Explorer (Context)
```

### Page Purposes

| Page | Question Answered |
|---|---|
| **Overview** | How much are we spending overall? By whom? By what? What's changed? |
| **Team Explorer** | Which teams are spending the most? Which teams have cost anomalies? |
| **Application Dashboard** | What workload is expensive? What's driving its cost? |
| **Resource Explorer** | Is this asset justified? Can we optimize it? |
| **Optimization Center** | Which cost-saving opportunities should we prioritize? |

### UX Rules

- Never present estimated savings or forecasts as confirmed actual savings
- Use charts for aggregated signals, tables for evidence, drawers for drill-down
- Global filters in URL state (when APIs connected)
- One chart per question; avoid data overload

---

## Critical Design Decisions

| # | Decision | Reason | Phase |
|---|---|---|---|
| 1 | PostgreSQL not Snowflake | Hackathon dataset ~500 rows | Phase 1 |
| 2 | Frontend first | Parallel development | Phase 2.0 |
| 3 | Mock APIs | Backend independent | Phase 2.0 |
| 4 | FastAPI not Flask | Type safety, OpenAPI auto-docs | Phase 2.3 |
| 5 | Canonical CostRecord | Clear contract between connectors/storage | Phase 1 |
| 6 | Pre-aggregated tables | 100x dashboard speed vs. computing on-the-fly | Phase 2.2 |
| 7 | Dependency injection | Testable, no global state | Phase 2.3 |
| 8 | Request-scoped sessions | Automatic rollback, connection pooling | Phase 2.3 |
| 9 | Services never touch ORM | Clear layer separation | Phase 2.3 |
| 10 | Structured logging with request_id | End-to-end production tracing | Phase 2.3 |

---

## Current Status

```
v1  Created ETL                            ✅ Phase 1
v2  Added frontend                         ✅ Phase 2.0
v3  Defined API contracts                  ✅ Phase 2.1
v4  Added PostgreSQL schema                ✅ Phase 2.2
v5  Designed FastAPI architecture          ✅ Phase 2.3
v6  Designed repository layer              ✅ Phase 2.4
v7  Design FastAPI execution flow          ✅ Phase 2.5
v8  Design backend QA strategy              ✅ Phase 2.6
v9  Implement FastAPI backend              ⏳ Phase 3 (NEXT)
v10 Connect frontend to backend            ⏳ Phase 4
v11 Add forecasting                        ⏳ Phase 5
v12 Add anomaly detection                  ⏳ Phase 6
v13 Add AI recommendations                 ⏳ Phase 7
```

---

## Next Immediate Actions (Phase 3)

### Priority Order

1. **Implement `app/main.py`** (FastAPI factory, middleware, lifecycle)
2. **Implement `app/config/`** (settings, logging, constants)
3. **Implement `app/database/`** (SQLAlchemy engine, ORM models)
4. **Implement `app/schemas/`** (Pydantic request/response DTOs)
5. **Implement `app/repositories/base.py`** (abstract interface)
6. **Implement minimum repositories** (FilterRepository, CostRepository, TeamRepository)
7. **Implement minimum services** (FilterService, OverviewService, TeamService)
8. **Implement minimum routes** (filters.py, overview.py, teams.py)
9. **Implement `app/utils/`** (exceptions, decorators, validators, formatters, query_builders)
10. **Implement `app/middleware/`** (logging, error_handler, timing)
11. **Write tests** following the Phase 2.6 test pyramid (unit, repository, API, integration, and performance baselines)
12. **Iteratively add remaining endpoints**

### Start With Minimum

These 3 endpoints power the first frontend screens:
```
GET /api/v1/filters
GET /api/v1/overview
GET /api/v1/teams
GET /api/v1/teams/{team_id}/dashboard
```

Then incrementally add remaining endpoints.

---

## Important Files to Preserve

Do **NOT** overwrite:

- ✅ `storage/schema.sql` (Phase 2.2)
- ✅ `pipeline.py` (Phase 1)
- ✅ `frontend/` (Phase 2.0)
- ✅ `memory.md` (this file)

---

## Session Handoff Notes

**For Next Session**:

1. Inspect `memory.md` first (current file)
2. Do not rewrite Phases 1–2.4
3. Focus on Phase 3 (backend implementation)
4. Update `memory.md` when completing phases

**Folder Structure to Create** (Phase 3):
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config/
│   ├── database/
│   ├── schemas/
│   ├── repositories/
│   ├── services/
│   ├── routes/
│   ├── utils/
│   └── middleware/
├── tests/
├── requirements.txt
└── .env.example
```

**Key Implementation Pattern**:
- Every route → delegates to service
- Every service → delegates to repository
- Every repository → executes one SQL query
- No business logic in routes or database layers
- Dependency injection for all dependencies
- Structured logging with request_id
- Type hints + Pydantic validation throughout

---

**Last Updated**: 2026-07-13 17:30 UTC  
**Phases Complete**: 1, 2.0, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6  
**Next Phase**: Phase 3 (FastAPI Backend Implementation)  
**Recommendation**: Start with FastAPI application factory and configuration layer
