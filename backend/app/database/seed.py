"""Seed realistic mock data matching the frontend dashboard expectations."""

import uuid
from datetime import date, datetime, timedelta
from decimal import Decimal

from sqlalchemy.orm import Session

from app.database.models import (
    AggDailyCost,
    AggMonthlyCost,
    Anomaly,
    BudgetTarget,
    DimApplication,
    DimBusinessUnit,
    DimEnvironment,
    DimProvider,
    DimRegion,
    DimResource,
    DimService,
    DimTeam,
    ForecastCost,
    OptimizationOpportunity,
    Recommendation,
)


def _id() -> str:
    return str(uuid.uuid4())


# Stable IDs for cross-referencing
PROVIDER_IDS = {"AWS": _id(), "Azure": _id(), "GCP": _id()}
ENV_IDS = {"prod": _id(), "staging": _id(), "dev": _id()}
BU_IDS = {"engineering": _id(), "operations": _id(), "corporate": _id()}
TEAM_IDS = {
    "Data Team": _id(),
    "Commercial": _id(),
    "Security": _id(),
    "IT": _id(),
    "Marketing": _id(),
}


def seed_database(db: Session) -> None:
    """Populate tables with realistic mock data."""

    # Check if already seeded
    if db.query(DimProvider).count() > 0:
        return

    # ── Providers ────────────────────────────────────────────────────────
    providers = {}
    for code, pid in PROVIDER_IDS.items():
        p = DimProvider(id=pid, provider_code=code, provider_name=f"{code} Cloud")
        db.add(p)
        providers[code] = p
    db.flush()

    # ── Environments ─────────────────────────────────────────────────────
    envs = {}
    for code, eid in ENV_IDS.items():
        e = DimEnvironment(id=eid, environment_code=code, environment_name=code.title())
        db.add(e)
        envs[code] = e
    db.flush()

    # ── Regions ──────────────────────────────────────────────────────────
    region_data = [
        ("us-east-1", "US East (N. Virginia)", "AWS"),
        ("us-west-2", "US West (Oregon)", "AWS"),
        ("eu-west-1", "EU (Ireland)", "AWS"),
        ("eastus", "East US", "Azure"),
        ("westeurope", "West Europe", "Azure"),
        ("us-central1", "US Central", "GCP"),
    ]
    regions = {}
    for rc, rn, prov in region_data:
        r = DimRegion(id=_id(), region_code=rc, region_name=rn, provider_id=PROVIDER_IDS[prov])
        db.add(r)
        regions[rc] = r
    db.flush()

    # ── Business Units ───────────────────────────────────────────────────
    bus = {}
    bu_names = {"engineering": "Engineering", "operations": "Operations", "corporate": "Corporate"}
    for code, bid in BU_IDS.items():
        bu = DimBusinessUnit(
            id=bid,
            business_unit_code=code,
            business_unit_name=bu_names[code],
            owner_email=f"{code}@costsight.io",
        )
        db.add(bu)
        bus[code] = bu
    db.flush()

    # ── Teams ────────────────────────────────────────────────────────────
    teams = {}
    team_bu_map = {
        "Data Team": "engineering",
        "Commercial": "operations",
        "Security": "operations",
        "IT": "engineering",
        "Marketing": "corporate",
    }
    team_costs = {
        "Data Team": [52000, 56000, 61000, 64000, 67000, 74200],
        "Commercial": [38000, 40000, 43000, 46000, 49000, 52800],
        "Security": [28000, 29000, 31000, 34000, 37000, 41600],
        "IT": [24000, 25000, 26000, 27000, 28000, 28400],
        "Marketing": [14000, 15000, 16000, 17000, 18000, 19900],
    }

    for name, tid in TEAM_IDS.items():
        t = DimTeam(
            id=tid,
            team_code=name.lower().replace(" ", "_"),
            team_name=name,
            business_unit_id=BU_IDS[team_bu_map[name]],
            owner_email=f"{name.lower().replace(' ', '.')}@costsight.io",
            cost_center=f"CC-{name[:3].upper()}",
        )
        db.add(t)
        teams[name] = t
    db.flush()

    # ── Services ─────────────────────────────────────────────────────────
    service_data = [
        ("EC2", "Elastic Compute", "AWS"),
        ("S3", "Simple Storage", "AWS"),
        ("RDS", "Relational DB", "AWS"),
        ("Lambda", "Serverless Functions", "AWS"),
        ("VMs", "Virtual Machines", "Azure"),
        ("Blob", "Blob Storage", "Azure"),
        ("SQL-DB", "Azure SQL", "Azure"),
        ("GCE", "Compute Engine", "GCP"),
        ("GCS", "Cloud Storage", "GCP"),
        ("BigQuery", "BigQuery", "GCP"),
    ]
    services = {}
    for sc, sn, prov in service_data:
        s = DimService(id=_id(), service_code=sc, service_name=sn, provider_id=PROVIDER_IDS[prov])
        db.add(s)
        services[sc] = s
    db.flush()

    # ── Applications ─────────────────────────────────────────────────────
    app_data = [
        ("Snowflake", "Data Team", 31400),
        ("PostgreSQL", "Data Team", 18800),
        ("Starburst", "Data Team", 12100),
        ("ServiceNow", "IT", 7900),
        ("Salesforce", "Commercial", 14200),
        ("HubSpot", "Marketing", 8600),
        ("Splunk", "Security", 11200),
        ("Datadog", "IT", 6800),
    ]
    apps = {}
    for aname, tname, _ in app_data:
        a = DimApplication(
            id=_id(),
            application_code=aname.lower(),
            application_name=aname,
            team_id=TEAM_IDS[tname],
            business_unit_id=BU_IDS[team_bu_map[tname]],
            owner_email=f"{aname.lower()}@costsight.io",
        )
        db.add(a)
        apps[aname] = a
    db.flush()

    # ── Resources ────────────────────────────────────────────────────────
    resource_data = [
        ("prod-etl-warehouse", "i-abc1234", "Data Team", "EC2", "AWS", "prod", 8200),
        ("postgres-orders-primary", "rds-xyz789", "Data Team", "RDS", "AWS", "prod", 5900),
        ("starburst-prod-cluster", "i-stb4567", "Data Team", "EC2", "AWS", "prod", 3800),
        ("data-lake-archive", "s3-archive-01", "Data Team", "S3", "AWS", "prod", 4100),
        ("dev-api-vm-02", "vm-dev-02", "IT", "VMs", "Azure", "dev", 2700),
        ("prod-api-gateway", "i-gw9012", "Commercial", "Lambda", "AWS", "prod", 3200),
        ("security-siem-cluster", "vm-siem-01", "Security", "VMs", "Azure", "prod", 4800),
        ("marketing-analytics", "gce-mkt-01", "Marketing", "GCE", "GCP", "prod", 2100),
        ("archive-backup-2023", "s3-bkp-2023", "Security", "S3", "AWS", "staging", 1900),
        ("inactive-user-seat", "lic-001", "Marketing", "S3", "AWS", "prod", 1100),
    ]
    resources = {}
    first_region_for_provider = {
        "AWS": list(regions.keys())[0],
        "Azure": "eastus",
        "GCP": "us-central1",
    }
    for rname, rid, tname, svc, prov, env, cost in resource_data:
        region_code = first_region_for_provider.get(prov, "us-east-1")
        r = DimResource(
            id=_id(),
            resource_identifier=rid,
            resource_name=rname,
            resource_type="instance",
            provider_id=PROVIDER_IDS[prov],
            service_id=services[svc].id,
            region_id=regions[region_code].id,
            team_id=TEAM_IDS[tname],
            application_id=apps[list(apps.keys())[0]].id,
            environment_id=ENV_IDS[env],
            last_seen_cost_usd=cost,
        )
        db.add(r)
        resources[rname] = r
    db.flush()

    # ── Monthly Cost Aggregates ──────────────────────────────────────────
    # Matches the frontend monthly trend: Jan–Jun 2026
    months = [date(2026, m, 1) for m in range(1, 7)]
    total_monthly = [182000, 194000, 207000, 214000, 219000, 245900]

    # Provider breakdown ratios (AWS ~66%, Azure ~25%, GCP ~9%)
    provider_ratios = {"AWS": 0.66, "Azure": 0.25, "GCP": 0.09}

    for i, month in enumerate(months):
        total = total_monthly[i]

        # Per-team monthly costs
        for tname, costs_list in team_costs.items():
            team_cost = costs_list[i]

            # Distribute across providers proportionally
            for prov, ratio in provider_ratios.items():
                prov_cost = round(team_cost * ratio, 2)
                agg = AggMonthlyCost(
                    id=_id(),
                    month_start_date=month,
                    team_id=TEAM_IDS[tname],
                    provider_id=PROVIDER_IDS[prov],
                    business_unit_id=BU_IDS[team_bu_map[tname]],
                    cost_usd=Decimal(str(prov_cost)),
                    record_count=10 + i * 2,
                    computed_at=datetime.utcnow(),
                )
                db.add(agg)

    # ── Daily Cost Aggregates (last 30 days) ─────────────────────────────
    today = date(2026, 6, 30)
    for day_offset in range(30):
        d = today - timedelta(days=day_offset)
        base_daily = 8200 + (day_offset % 7) * 200
        for tname, tid in TEAM_IDS.items():
            team_factor = {"Data Team": 1.5, "Commercial": 1.1, "Security": 0.85, "IT": 0.6, "Marketing": 0.4}
            daily_cost = round(base_daily * team_factor.get(tname, 1.0) / 5, 2)
            for prov, ratio in provider_ratios.items():
                agg = AggDailyCost(
                    id=_id(),
                    cost_date=d,
                    team_id=tid,
                    provider_id=PROVIDER_IDS[prov],
                    business_unit_id=BU_IDS[team_bu_map[tname]],
                    cost_usd=Decimal(str(round(daily_cost * ratio, 2))),
                    record_count=5,
                    computed_at=datetime.utcnow(),
                )
                db.add(agg)

    # ── Optimization Opportunities ───────────────────────────────────────
    opps = [
        ("Rightsizing", "Data Team", "prod-etl-warehouse", "AWS", 4200, 94, "High", "New",
         "Downsize from r5.4xlarge to r5.2xlarge — CPU avg utilization is 18%."),
        ("Idle Resource", "IT", "dev-api-vm-02", "Azure", 2700, 91, "High", "Investigating",
         "VM has had 0% CPU for 14 days. Consider stopping or deleting."),
        ("Unused Storage", "Security", "archive-backup-2023", "AWS", 1900, 84, "Medium", "New",
         "S3 bucket has not been accessed in 6 months. Move to Glacier or delete."),
        ("Unused License", "Marketing", "inactive-user-seat", "AWS", 1100, 72, "Medium", "Accepted",
         "SaaS license seat unused for 90+ days. Reassign or cancel."),
        ("Reserved Instance", "Data Team", "postgres-orders-primary", "AWS", 3100, 88, "High", "New",
         "RDS instance running on-demand for 8+ months. Purchase 1-year RI for 38% savings."),
        ("Rightsizing", "Commercial", "prod-api-gateway", "AWS", 1800, 76, "Medium", "New",
         "Lambda memory over-provisioned at 1024MB. 256MB sufficient based on traces."),
    ]
    for otype, tname, rname, prov, savings, prio, conf, status, rec in opps:
        o = OptimizationOpportunity(
            id=_id(),
            opportunity_type=otype,
            team_id=TEAM_IDS[tname],
            resource_id=resources[rname].id if rname in resources else None,
            provider_id=PROVIDER_IDS[prov],
            current_monthly_cost_usd=Decimal(str(savings * 3)),
            estimated_savings_monthly_usd=Decimal(str(savings)),
            savings_confidence=conf,
            recommendation=rec,
            priority=prio,
            status=status,
        )
        db.add(o)

    # ── Anomalies ────────────────────────────────────────────────────────
    anomalies = [
        (date(2026, 6, 28), "Data Team", "SPIKE", 2400, 4100, 70.8, "HIGH",
         "Data Team compute cost spiked 71% — possible runaway ETL job."),
        (date(2026, 6, 25), "Security", "SPIKE", 1300, 2100, 61.5, "HIGH",
         "Security SIEM storage costs spiked — log volume surge detected."),
        (date(2026, 6, 22), "Commercial", "TREND_CHANGE", 1700, 2200, 29.4, "MEDIUM",
         "Commercial team spend trend shifted upward — new Salesforce tier activated."),
        (date(2026, 6, 15), "IT", "DROP", 980, 420, -57.1, "MEDIUM",
         "IT spend dropped 57% — dev environment shutdown (expected)."),
        (date(2026, 6, 10), "Marketing", "OUTLIER", 650, 1200, 84.6, "LOW",
         "Marketing analytics spike — likely a one-time campaign data pull."),
    ]
    for adate, tname, atype, baseline, actual, var_pct, sev, desc in anomalies:
        a = Anomaly(
            id=_id(),
            anomaly_date=adate,
            team_id=TEAM_IDS[tname],
            provider_id=PROVIDER_IDS["AWS"],
            anomaly_type=atype,
            baseline_cost_usd=Decimal(str(baseline)),
            actual_cost_usd=Decimal(str(actual)),
            variance_pct=var_pct,
            severity=sev,
            description=desc,
        )
        db.add(a)

    # ── Forecasts ────────────────────────────────────────────────────────
    forecast_months = [date(2026, 7, 1), date(2026, 8, 1), date(2026, 9, 1)]
    forecast_amounts = [271400, 289500, 305000]
    for i, fm in enumerate(forecast_months):
        amt = forecast_amounts[i]
        fc = ForecastCost(
            id=_id(),
            forecast_date=fm,
            forecast_amount_usd=Decimal(str(amt)),
            forecast_method="LINEAR_REGRESSION",
            confidence_lower_bound_usd=Decimal(str(round(amt * 0.9))),
            confidence_upper_bound_usd=Decimal(str(round(amt * 1.1))),
            history_months_used=6,
        )
        db.add(fc)

    # Per-team forecasts
    for tname, costs_list in team_costs.items():
        last_cost = costs_list[-1]
        growth = (costs_list[-1] - costs_list[-2]) / costs_list[-2]
        for j, fm in enumerate(forecast_months):
            projected = round(last_cost * (1 + growth) ** (j + 1), 2)
            fc = ForecastCost(
                id=_id(),
                forecast_date=fm,
                team_id=TEAM_IDS[tname],
                forecast_amount_usd=Decimal(str(projected)),
                forecast_method="LINEAR_REGRESSION",
                confidence_lower_bound_usd=Decimal(str(round(projected * 0.88, 2))),
                confidence_upper_bound_usd=Decimal(str(round(projected * 1.12, 2))),
                history_months_used=6,
            )
            db.add(fc)

    # ── Budgets ──────────────────────────────────────────────────────────
    budget_month = date(2026, 6, 1)
    team_budgets = {
        "Data Team": 85000,
        "Commercial": 60000,
        "Security": 48000,
        "IT": 32000,
        "Marketing": 24000,
    }
    for tname, budget in team_budgets.items():
        b = BudgetTarget(
            id=_id(),
            month_start_date=budget_month,
            team_id=TEAM_IDS[tname],
            budget_amount_usd=Decimal(str(budget)),
            alerting_threshold_pct=85.0,
            set_by="admin@costsight.io",
        )
        db.add(b)

    # Overall budget
    b = BudgetTarget(
        id=_id(),
        month_start_date=budget_month,
        budget_amount_usd=Decimal("280000"),
        alerting_threshold_pct=85.0,
        set_by="cfo@costsight.io",
    )
    db.add(b)

    # ── Recommendations ──────────────────────────────────────────────────
    recs = [
        ("Cost Optimization", "Migrate to Reserved Instances",
         "Your top 5 EC2 instances have been running on-demand for 8+ months. Purchasing 1-year Reserved Instances could save an estimated $14,200/month (38% reduction).",
         "HIGH", 14200, "Data Team", "AWS", "purchase_ri", 0.92),
        ("Resource Rightsizing", "Rightsize Over-Provisioned Instances",
         "Analysis of CPU and memory utilization shows 12 instances averaging below 20% usage. Downsizing to the next smaller instance family would save $8,400/month.",
         "HIGH", 8400, "Data Team", "AWS", "resize_instance", 0.88),
        ("Idle Resource Cleanup", "Terminate Idle Dev Resources",
         "7 development VMs and 3 storage volumes have shown zero traffic for 14+ days. Terminating these idle resources would save $4,300/month.",
         "MEDIUM", 4300, "IT", "Azure", "terminate_resource", 0.85),
        ("Storage Optimization", "Archive Cold Data to Glacier",
         "23TB of S3 data has not been accessed in 6+ months. Moving to S3 Glacier Deep Archive would reduce storage costs by $2,100/month (78% savings on storage tier).",
         "MEDIUM", 2100, "Security", "AWS", "change_storage_tier", 0.90),
        ("License Management", "Reclaim Unused SaaS Licenses",
         "14 SaaS license seats across ServiceNow, Salesforce, and HubSpot have been inactive for 90+ days. Reclaiming these seats saves $1,800/month.",
         "LOW", 1800, "Marketing", "AWS", "reclaim_license", 0.78),
        ("Architecture Review", "Consolidate Redundant Services",
         "Two overlapping monitoring stacks (Datadog + Splunk) are running concurrently. Consolidating to a single platform could save $3,200/month.",
         "MEDIUM", 3200, "IT", "AWS", "consolidate_service", 0.72),
    ]
    for cat, title, desc, impact, savings, tname, prov, action, confidence in recs:
        r = Recommendation(
            id=_id(),
            category=cat,
            title=title,
            description=desc,
            impact=impact,
            estimated_savings_usd=Decimal(str(savings)),
            team_id=TEAM_IDS[tname],
            provider_id=PROVIDER_IDS[prov],
            action_type=action,
            confidence_score=confidence,
        )
        db.add(r)

    db.commit()
