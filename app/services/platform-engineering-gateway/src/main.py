"""
Module 5: Platform Engineering & Advanced Automation — Unified Mega-Lab Gateway

Covers Lessons 23-27 in a single SmartDine scenario:
  Lesson 23: Developer Experience (DevEx) Engineering
  Lesson 24: Internal Developer Platform (IDP) Design
  Lesson 25: GitOps & Progressive Delivery
  Lesson 26: Service Mesh & API Gateway Operations
  Lesson 27: Infrastructure as Code 2.0

All responses are simulated for educational purposes (mock mode).
"""

import os
import time
import random
import json
import math
import hashlib
from datetime import datetime, timedelta
from collections import defaultdict, deque
from copy import deepcopy
from flask import Flask, jsonify, request
from prometheus_client import (
    Counter, Histogram, Gauge, Summary,
    generate_latest, CONTENT_TYPE_LATEST,
)

app = Flask(__name__)

SMARTDINE_SCENARIO = {
    "name": "SmartDine Platform Engineering Transformation",
    "context": "SmartDine is scaling from 50 to 200 restaurants across 20 cities. "
               "The 80-person engineering team is drowning: 6-week onboarding, 42% time "
               "on toil, manual deployments causing 4-hour rollbacks, plaintext service "
               "communication with cascading failures, and snowflake infrastructure taking "
               "9 weeks to provision. The CTO has mandated a complete platform engineering "
               "overhaul before the global launch deadline.",
    "teams": ["ordering-team", "payments-team", "kitchen-team", "analytics-team", "platform-team"],
    "services": [
        "order-api", "payment-api", "kitchen-display", "menu-service",
        "notification-service", "analytics-api", "auth-service", "delivery-tracker",
    ],
    "regions": ["us-west", "us-east", "eu-west", "ap-south"],
}

DEVEX_CONFIG = {
    "ci_pipeline_parallel_jobs": 1,
    "ci_cache_enabled": True,
    "onboarding_automation_enabled": True,
    "template_count": 5,
    "satisfaction_survey_enabled": True,
    "toil_tracking_enabled": True,
    "golden_path_enforcement": "recommended",
    "doc_search_enabled": True,
}

IDP_CONFIG = {
    "self_service_enabled": True,
    "portal_name": "SmartDine Developer Portal",
    "catalog_auto_discovery": True,
    "template_approval_required": False,
    "resource_quota_per_team": {
        "databases": 5,
        "services": 20,
        "environments": 3,
    },
    "sla_target_percent": 99.5,
}

GITOPS_CONFIG = {
    "sync_interval_seconds": 180,
    "auto_sync_enabled": True,
    "self_heal_enabled": True,
    "prune_enabled": True,
    "canary_initial_weight": 5,
    "canary_steps": [5, 25, 50, 100],
    "rollback_error_threshold": 0.05,
    "rollback_latency_threshold_ms": 500,
    "promotion_gates": ["dev", "staging", "production"],
}

MESH_CONFIG = {
    "mtls_mode": "STRICT",
    "circuit_breaker_consecutive_errors": 3,
    "circuit_breaker_ejection_seconds": 30,
    "retry_attempts": 3,
    "retry_per_try_timeout_ms": 2000,
    "timeout_ms": 10000,
    "rate_limit_per_minute": 1000,
    "load_balancing": "LEAST_CONN",
    "tracing_sample_rate": 1.0,
}

IAC_CONFIG = {
    "drift_check_interval_minutes": 60,
    "auto_remediate_minor_drift": True,
    "policy_enforcement": "mandatory",
    "cost_limit_monthly": 50000,
    "approved_instance_types": ["t3.medium", "t3.large", "m5.xlarge"],
    "backup_retention_days": 30,
    "encryption_required": True,
    "testing_enabled": True,
}

# Prometheus Metrics

API_REQUESTS = Counter("m5_api_requests_total", "API requests", ["endpoint"])

CI_BUILD_TIME = Histogram("m5_ci_build_seconds", "CI build time",
                          buckets=[60, 120, 300, 600, 900, 1800, 2700])
ONBOARDING_DAYS = Gauge("m5_onboarding_days", "Days to developer productivity")
DEVELOPER_SATISFACTION = Gauge("m5_developer_satisfaction", "Developer satisfaction score (1-10)")
TOIL_HOURS = Gauge("m5_toil_hours_per_week", "Toil hours per developer per week")
DEPLOY_FREQUENCY = Gauge("m5_deploy_frequency_per_day", "Deployments per day")
TEMPLATE_ADOPTION = Gauge("m5_template_adoption_percent", "Template adoption rate")

PORTAL_DAU = Gauge("m5_portal_dau", "Portal daily active users")
SELF_SERVICE_RATE = Gauge("m5_self_service_rate_percent", "Self-service usage rate")
CATALOG_SERVICES = Gauge("m5_catalog_services_total", "Services in catalog")
RESOURCE_PROVISION_TIME = Histogram("m5_resource_provision_seconds", "Resource provisioning time",
                                    buckets=[5, 30, 60, 300, 600, 3600])

GITOPS_SYNC_STATUS = Gauge("m5_gitops_sync_status", "GitOps sync status (1=synced, 0=out-of-sync)")
CANARY_WEIGHT = Gauge("m5_canary_weight_percent", "Current canary traffic weight")
ROLLBACK_COUNT = Counter("m5_rollback_total", "Rollbacks triggered", ["reason"])
DRIFT_CORRECTIONS = Counter("m5_drift_corrections_total", "Drift auto-corrections")

MTLS_CONNECTIONS = Gauge("m5_mtls_connections_active", "Active mTLS connections")
CIRCUIT_BREAKER_OPEN = Gauge("m5_circuit_breaker_open", "Open circuit breakers")
MESH_LATENCY = Histogram("m5_mesh_latency_ms", "Service mesh overhead latency",
                         buckets=[0.5, 1, 2, 5, 10, 20, 50])
REQUEST_SUCCESS_RATE = Gauge("m5_request_success_rate", "Request success rate")

IAC_APPLY_SUCCESS = Counter("m5_iac_apply_total", "IaC apply operations", ["result"])
POLICY_VIOLATIONS = Counter("m5_policy_violations_total", "Policy violations detected", ["policy"])
INFRA_COST_MONTHLY = Gauge("m5_infra_cost_monthly", "Monthly infrastructure cost estimate")
DRIFT_INCIDENTS = Counter("m5_drift_incidents_total", "Infrastructure drift incidents", ["severity"])

# In-Memory Data Stores

devex_surveys = []
onboarding_records = []
ci_builds = []
service_catalog = {}
provision_requests = []
portal_activity = []
gitops_applications = {}
deployment_history = []
canary_rollouts = []
mesh_topology = {}
trace_store = []
circuit_breaker_state = {}
iac_modules = {}
iac_applies = []
drift_events = []
policy_checks = []

SERVICE_TEMPLATES = {
    "web-api-go": {
        "name": "Go Web API", "language": "go", "type": "web-api",
        "includes": ["CI/CD pipeline", "Kubernetes manifests", "Prometheus metrics",
                     "Health checks", "Structured logging", "Unit tests"],
        "setup_time_minutes": 5, "golden_path": True,
    },
    "web-api-python": {
        "name": "Python FastAPI", "language": "python", "type": "web-api",
        "includes": ["CI/CD pipeline", "Kubernetes manifests", "Prometheus metrics",
                     "Health checks", "Structured logging", "pytest suite"],
        "setup_time_minutes": 5, "golden_path": True,
    },
    "event-worker-go": {
        "name": "Go Event Worker", "language": "go", "type": "event-worker",
        "includes": ["CI/CD pipeline", "Kubernetes manifests", "Kafka consumer",
                     "Dead letter queue", "Retry logic", "Health checks"],
        "setup_time_minutes": 5, "golden_path": True,
    },
    "frontend-react": {
        "name": "React Frontend", "language": "typescript", "type": "frontend",
        "includes": ["CI/CD pipeline", "CDN deployment", "Playwright tests",
                     "Lighthouse CI", "Feature flags", "Error tracking"],
        "setup_time_minutes": 5, "golden_path": True,
    },
    "data-pipeline": {
        "name": "Data Pipeline", "language": "python", "type": "data-pipeline",
        "includes": ["Airflow DAG", "dbt models", "Great Expectations tests",
                     "S3 staging", "Monitoring", "Data catalog entry"],
        "setup_time_minutes": 8, "golden_path": True,
    },
}

for svc in SMARTDINE_SCENARIO["services"]:
    service_catalog[svc] = {
        "name": svc,
        "owner": random.choice(SMARTDINE_SCENARIO["teams"]),
        "type": "web-api",
        "language": random.choice(["go", "python", "typescript"]),
        "lifecycle": "production",
        "dependencies": [],
        "health": "HEALTHY",
        "deploy_count_30d": random.randint(10, 80),
        "last_deploy": "2024-02-01T10:00:00Z",
        "in_catalog": True,
    }

service_catalog["order-api"]["dependencies"] = ["payment-api", "kitchen-display", "notification-service"]
service_catalog["payment-api"]["dependencies"] = ["auth-service", "notification-service"]
service_catalog["kitchen-display"]["dependencies"] = ["order-api", "menu-service"]
service_catalog["delivery-tracker"]["dependencies"] = ["order-api", "notification-service"]
service_catalog["analytics-api"]["dependencies"] = ["order-api", "payment-api"]

for svc_name in SMARTDINE_SCENARIO["services"]:
    gitops_applications[svc_name] = {
        "name": svc_name,
        "sync_status": "Synced",
        "health": "Healthy",
        "revision": f"abc{random.randint(1000,9999)}",
        "last_sync": datetime.utcnow().isoformat() + "Z",
        "auto_sync": GITOPS_CONFIG["auto_sync_enabled"],
        "self_heal": GITOPS_CONFIG["self_heal_enabled"],
        "namespace": "production",
        "version": f"v1.{random.randint(0,9)}.{random.randint(0,15)}",
    }

MESH_SERVICES = {}
for svc_name in SMARTDINE_SCENARIO["services"]:
    MESH_SERVICES[svc_name] = {
        "name": svc_name,
        "sidecar_injected": True,
        "mtls_status": "STRICT",
        "protocol": "HTTP/2",
        "retries_configured": True,
        "circuit_breaker": "CLOSED",
        "instances": random.randint(2, 5),
        "rps": random.randint(50, 300),
        "success_rate": round(random.uniform(0.97, 0.999), 4),
        "p50_latency_ms": round(random.uniform(5, 30), 1),
        "p99_latency_ms": round(random.uniform(50, 200), 1),
    }
    circuit_breaker_state[svc_name] = "CLOSED"

IAC_MODULES_DATA = {
    "database-postgresql": {
        "name": "database-postgresql", "provider": "aws",
        "resource_type": "aws_db_instance", "version": "2.3.0",
        "monthly_cost": 87.00, "compliant": True,
        "last_apply": "2024-01-20T10:00:00Z",
        "state": "applied", "drift_status": "clean",
        "config": {
            "instance_class": "db.t3.medium", "storage_gb": 100,
            "engine": "postgresql", "engine_version": "15.4",
            "multi_az": True, "encrypted": True,
            "backup_retention_days": 30,
        },
    },
    "kubernetes-cluster": {
        "name": "kubernetes-cluster", "provider": "aws",
        "resource_type": "aws_eks_cluster", "version": "1.5.0",
        "monthly_cost": 450.00, "compliant": True,
        "last_apply": "2024-01-18T08:00:00Z",
        "state": "applied", "drift_status": "clean",
        "config": {
            "cluster_version": "1.28", "node_count": 6,
            "node_type": "m5.xlarge", "region": "us-east-1",
            "encrypted": True, "logging_enabled": True,
        },
    },
    "redis-cache": {
        "name": "redis-cache", "provider": "aws",
        "resource_type": "aws_elasticache_cluster", "version": "1.2.0",
        "monthly_cost": 65.00, "compliant": True,
        "last_apply": "2024-01-22T14:00:00Z",
        "state": "applied", "drift_status": "clean",
        "config": {
            "engine": "redis", "node_type": "cache.t3.medium",
            "num_cache_nodes": 2, "encrypted": True,
        },
    },
    "s3-storage": {
        "name": "s3-storage", "provider": "aws",
        "resource_type": "aws_s3_bucket", "version": "3.1.0",
        "monthly_cost": 23.00, "compliant": True,
        "last_apply": "2024-01-25T09:00:00Z",
        "state": "applied", "drift_status": "clean",
        "config": {
            "versioning": True, "encryption": "AES256",
            "lifecycle_rules": True, "public_access_blocked": True,
        },
    },
    "vpc-network": {
        "name": "vpc-network", "provider": "aws",
        "resource_type": "aws_vpc", "version": "4.0.0",
        "monthly_cost": 0.00, "compliant": True,
        "last_apply": "2024-01-15T07:00:00Z",
        "state": "applied", "drift_status": "clean",
        "config": {
            "cidr_block": "10.0.0.0/16", "enable_dns_support": True,
            "nat_gateway": True, "flow_logs_enabled": True,
        },
    },
}

iac_modules.update(IAC_MODULES_DATA)


def _compute_hash(data: str) -> str:
    return "sha256:" + hashlib.sha256(data.encode()).hexdigest()[:32]


# Initialize Gauges

ONBOARDING_DAYS.set(42.0)
DEVELOPER_SATISFACTION.set(5.2)
TOIL_HOURS.set(17.0)
DEPLOY_FREQUENCY.set(0.4)
TEMPLATE_ADOPTION.set(23.0)
PORTAL_DAU.set(12)
SELF_SERVICE_RATE.set(15.0)
CATALOG_SERVICES.set(len(service_catalog))
GITOPS_SYNC_STATUS.set(1.0)
CANARY_WEIGHT.set(0.0)
MTLS_CONNECTIONS.set(len(MESH_SERVICES) * 3)
CIRCUIT_BREAKER_OPEN.set(0)
REQUEST_SUCCESS_RATE.set(0.985)
INFRA_COST_MONTHLY.set(625.0)


# HEALTH, METRICS, OVERVIEW

@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "service": "SmartDine Platform Engineering Gateway",
        "module": 5,
        "mode": "mock",
        "timestamp": datetime.utcnow().isoformat()
    })


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


@app.route("/overview")
def overview():
    API_REQUESTS.labels(endpoint="/overview").inc()
    return jsonify({
        "module": "Module 5: Platform Engineering & Advanced Automation",
        "scenario": SMARTDINE_SCENARIO["name"],
        "description": SMARTDINE_SCENARIO["context"],
        "lessons_covered": {
            "lesson_23": "Developer Experience (DevEx) Engineering",
            "lesson_24": "Internal Developer Platform (IDP) Design",
            "lesson_25": "GitOps & Progressive Delivery",
            "lesson_26": "Service Mesh & API Gateway Operations",
            "lesson_27": "Infrastructure as Code 2.0",
        },
        "stats": {
            "services_in_catalog": len(service_catalog),
            "templates_available": len(SERVICE_TEMPLATES),
            "gitops_applications": len(gitops_applications),
            "mesh_services": len(MESH_SERVICES),
            "iac_modules": len(iac_modules),
            "ci_builds_run": len(ci_builds),
            "deployments": len(deployment_history),
            "drift_events": len(drift_events),
        },
        "configs": {
            "devex": DEVEX_CONFIG,
            "idp": IDP_CONFIG,
            "gitops": GITOPS_CONFIG,
            "mesh": MESH_CONFIG,
            "iac": IAC_CONFIG,
        },
    })


# LESSON 23: DEVELOPER EXPERIENCE (DevEx) ENGINEERING

@app.route("/devex/survey", methods=["POST"])
def devex_survey():
    """Run developer experience survey (SPACE framework)"""
    API_REQUESTS.labels(endpoint="/devex/survey").inc()
    data = request.json or {}

    team = data.get("team", "all")
    parallel_jobs = DEVEX_CONFIG["ci_pipeline_parallel_jobs"]

    if parallel_jobs >= 4:
        ci_time_min = random.uniform(10, 14)
        satisfaction = round(random.uniform(8.0, 9.2), 1)
        toil_hrs = round(random.uniform(5, 7), 1)
        nps = random.randint(55, 72)
        productive_pct = random.randint(85, 94)
        deploy_freq = round(random.uniform(12, 20), 1)
    else:
        ci_time_min = random.uniform(40, 50)
        satisfaction = round(random.uniform(4.8, 5.6), 1)
        toil_hrs = round(random.uniform(15, 19), 1)
        nps = random.randint(8, 18)
        productive_pct = random.randint(38, 48)
        deploy_freq = round(random.uniform(0.2, 0.6), 1)

    survey_result = {
        "id": f"SURVEY-{len(devex_surveys)+1:03d}",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "team": team,
        "respondents": random.randint(60, 80),
        "space_metrics": {
            "satisfaction": {
                "score": satisfaction,
                "scale": "1-10",
                "nps": nps,
                "very_satisfied_pct": round(satisfaction * 8.5, 1),
            },
            "performance": {
                "deploy_frequency_per_day": deploy_freq,
                "lead_time_hours": round(48.0 / (parallel_jobs * 2), 1) if parallel_jobs >= 4 else 72.0,
                "change_failure_rate_pct": round(random.uniform(6, 10), 1) if parallel_jobs >= 4 else round(random.uniform(22, 28), 1),
                "mttr_minutes": random.randint(20, 45) if parallel_jobs >= 4 else random.randint(180, 300),
            },
            "activity": {
                "ci_build_time_minutes": round(ci_time_min, 1),
                "ci_parallel_jobs": parallel_jobs,
                "deploys_per_week": round(deploy_freq * 5, 1),
                "prs_merged_per_week": random.randint(60, 120) if parallel_jobs >= 4 else random.randint(15, 30),
            },
            "communication": {
                "doc_search_time_seconds": 30 if parallel_jobs >= 4 else 1800,
                "onboarding_days": 3 if parallel_jobs >= 4 else 42,
                "knowledge_sharing_score": round(random.uniform(8, 9.5), 1) if parallel_jobs >= 4 else round(random.uniform(3, 5), 1),
            },
            "efficiency": {
                "toil_hours_per_week": toil_hrs,
                "toil_percentage": round(toil_hrs / 40 * 100, 1),
                "feeling_productive_pct": productive_pct,
                "flow_state_hours_per_day": round(random.uniform(4, 6), 1) if parallel_jobs >= 4 else round(random.uniform(1.5, 2.5), 1),
            },
        },
        "top_pain_points": [
            "Slow CI/CD pipeline (45 min builds)" if parallel_jobs < 4 else "Minor: Test flakiness in staging",
            "Outdated documentation" if parallel_jobs < 4 else "Minor: Dashboard loading time",
            "Manual infrastructure provisioning (5-day tickets)" if parallel_jobs < 4 else "Minor: Cross-team API versioning",
        ],
        "ci_config": {
            "parallel_jobs": parallel_jobs,
            "cache_enabled": DEVEX_CONFIG["ci_cache_enabled"],
        },
    }
    devex_surveys.append(survey_result)

    DEVELOPER_SATISFACTION.set(satisfaction)
    TOIL_HOURS.set(toil_hrs)
    DEPLOY_FREQUENCY.set(deploy_freq)
    CI_BUILD_TIME.observe(ci_time_min * 60)

    return jsonify({
        "survey_result": survey_result,
        "before_vs_after": {
            "ci_build_time": {"before": "45 min (serial)", "current": f"{round(ci_time_min,1)} min ({parallel_jobs} parallel jobs)"},
            "satisfaction": {"before": "5.2/10", "current": f"{satisfaction}/10"},
            "toil": {"before": "17 hrs/week (42%)", "current": f"{toil_hrs} hrs/week ({round(toil_hrs/40*100,1)}%)"},
        },
        "lesson": "23 - Developer Experience Engineering",
    })


@app.route("/devex/onboard", methods=["POST"])
def devex_onboard():
    """Simulate developer onboarding flow"""
    API_REQUESTS.labels(endpoint="/devex/onboard").inc()
    data = request.json or {}

    engineer_name = data.get("name", "new-engineer")
    team = data.get("team", random.choice(SMARTDINE_SCENARIO["teams"]))

    parallel_jobs = DEVEX_CONFIG["ci_pipeline_parallel_jobs"]
    automated = DEVEX_CONFIG["onboarding_automation_enabled"]

    if automated and parallel_jobs >= 4:
        steps = [
            {"step": 1, "action": "Run setup script", "duration": "30 minutes", "status": "AUTOMATED"},
            {"step": 2, "action": "Portal tour + create first service", "duration": "2 hours", "status": "GUIDED"},
            {"step": 3, "action": "Pair programming with buddy", "duration": "1 day", "status": "SCHEDULED"},
            {"step": 4, "action": "First production deploy (supervised)", "duration": "1 day", "status": "READY"},
        ]
        total_days = 3
        first_deploy = "Day 4"
    else:
        steps = [
            {"step": 1, "action": "Paperwork and laptop setup", "duration": "3 days", "status": "MANUAL"},
            {"step": 2, "action": "Read documentation (outdated)", "duration": "1 week", "status": "MANUAL"},
            {"step": 3, "action": "Submit access tickets and wait", "duration": "2 weeks", "status": "BLOCKED"},
            {"step": 4, "action": "Figure out build system", "duration": "1 week", "status": "MANUAL"},
            {"step": 5, "action": "First commit attempt", "duration": "1 week", "status": "STRUGGLING"},
            {"step": 6, "action": "First production deploy", "duration": "1 week", "status": "DELAYED"},
        ]
        total_days = 42
        first_deploy = "Week 6"

    record = {
        "id": f"ONB-{len(onboarding_records)+1:03d}",
        "engineer": engineer_name,
        "team": team,
        "onboarding_type": "automated" if (automated and parallel_jobs >= 4) else "manual",
        "steps": steps,
        "total_days_to_productive": total_days,
        "first_production_deploy": first_deploy,
        "accounts_provisioned": [
            "GitHub (org + team access)",
            "Kubernetes (namespace access)",
            "Developer Portal (full access)",
            "CI/CD (pipeline access)",
            "Monitoring (Grafana + PagerDuty)",
        ] if (automated and parallel_jobs >= 4) else ["GitHub (pending approval)"],
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    onboarding_records.append(record)
    ONBOARDING_DAYS.set(total_days)

    return jsonify({
        "onboarding": record,
        "comparison": {
            "traditional": "6 weeks to first production deploy",
            "devex": "3 days to first production deploy",
            "improvement": "14x faster",
        },
        "lesson": "23 - Developer Experience Engineering",
    })


@app.route("/devex/ci/build", methods=["POST"])
def devex_ci_build():
    """Simulate CI/CD pipeline build"""
    API_REQUESTS.labels(endpoint="/devex/ci/build").inc()
    data = request.json or {}

    service = data.get("service", "order-api")
    parallel_jobs = DEVEX_CONFIG["ci_pipeline_parallel_jobs"]
    cache_enabled = DEVEX_CONFIG["ci_cache_enabled"]

    if parallel_jobs >= 4:
        build_time = random.uniform(8, 14)
        stages = [
            {"name": "checkout", "duration_s": 3, "parallel": False},
            {"name": "cache-restore", "duration_s": 5 if cache_enabled else 0, "parallel": False},
            {"name": "build", "duration_s": random.randint(90, 150), "parallel": False},
            {"name": "unit-tests", "duration_s": random.randint(60, 90), "parallel": True, "job": 1},
            {"name": "integration-tests", "duration_s": random.randint(90, 120), "parallel": True, "job": 2},
            {"name": "security-scan", "duration_s": random.randint(45, 75), "parallel": True, "job": 3},
            {"name": "lint-check", "duration_s": random.randint(15, 30), "parallel": True, "job": 4},
        ]
        pipeline_type = f"parallel ({parallel_jobs} jobs)"
    else:
        build_time = random.uniform(40, 50)
        stages = [
            {"name": "checkout", "duration_s": 3, "parallel": False},
            {"name": "build", "duration_s": random.randint(300, 420), "parallel": False},
            {"name": "unit-tests", "duration_s": random.randint(300, 420), "parallel": False},
            {"name": "integration-tests", "duration_s": random.randint(480, 660), "parallel": False},
            {"name": "security-scan", "duration_s": random.randint(300, 420), "parallel": False},
            {"name": "lint-check", "duration_s": random.randint(120, 180), "parallel": False},
        ]
        pipeline_type = "serial (1 job)"

    result = random.choices(["SUCCESS", "FAILURE"], weights=[92, 8])[0]

    build_record = {
        "id": f"BUILD-{len(ci_builds)+1:04d}",
        "service": service,
        "pipeline_type": pipeline_type,
        "parallel_jobs": parallel_jobs,
        "cache_enabled": cache_enabled,
        "total_time_minutes": round(build_time, 1),
        "stages": stages,
        "result": result,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    ci_builds.append(build_record)
    CI_BUILD_TIME.observe(build_time * 60)

    return jsonify({
        "build": build_record,
        "optimization": {
            "serial_time": "45 min",
            "parallel_time": "12 min",
            "improvement": "73% faster",
            "current": f"{round(build_time,1)} min ({pipeline_type})",
        },
        "lesson": "23 - Developer Experience Engineering",
    })


@app.route("/devex/templates", methods=["GET"])
def devex_templates():
    """List available service templates (golden paths)"""
    API_REQUESTS.labels(endpoint="/devex/templates").inc()

    templates = []
    for tid, tpl in SERVICE_TEMPLATES.items():
        templates.append({
            "template_id": tid,
            **tpl,
            "usage_count": random.randint(5, 30),
        })

    TEMPLATE_ADOPTION.set(round(random.uniform(85, 97), 1) if DEVEX_CONFIG["ci_pipeline_parallel_jobs"] >= 4 else 23.0)

    return jsonify({
        "templates": templates,
        "golden_path_enforcement": DEVEX_CONFIG["golden_path_enforcement"],
        "benefit": "Service creation: 3-5 days (manual) to 5 minutes (template)",
        "lesson": "23 - Developer Experience Engineering",
    })


# LESSON 24: INTERNAL DEVELOPER PLATFORM (IDP) DESIGN

@app.route("/idp/catalog", methods=["GET"])
def idp_catalog():
    """View the service catalog"""
    API_REQUESTS.labels(endpoint="/idp/catalog").inc()

    services = []
    for name, svc in service_catalog.items():
        services.append({
            **svc,
            "scorecard": {
                "documentation": random.choice(["GOLD", "SILVER", "BRONZE"]),
                "testing": random.choice(["GOLD", "SILVER"]),
                "security": random.choice(["GOLD", "SILVER", "BRONZE"]),
                "monitoring": random.choice(["GOLD", "SILVER"]),
            },
        })

    CATALOG_SERVICES.set(len(services))

    return jsonify({
        "catalog": {
            "total_services": len(services),
            "services": services,
        },
        "portal": IDP_CONFIG["portal_name"],
        "benefit": "All services discoverable in one place (was: scattered across 10 wikis)",
        "lesson": "24 - Internal Developer Platform Design",
    })


@app.route("/idp/catalog/<service_name>", methods=["GET"])
def idp_service_detail(service_name):
    """View details for a specific service"""
    API_REQUESTS.labels(endpoint="/idp/catalog/detail").inc()

    svc = service_catalog.get(service_name)
    if not svc:
        return jsonify({"error": f"Service '{service_name}' not found in catalog"}), 404

    deps = svc.get("dependencies", [])
    dep_details = []
    for d in deps:
        dep_svc = service_catalog.get(d, {})
        dep_details.append({
            "name": d,
            "health": dep_svc.get("health", "UNKNOWN"),
            "owner": dep_svc.get("owner", "unknown"),
        })

    return jsonify({
        "service": {
            **svc,
            "dependency_details": dep_details,
            "api_docs": f"https://portal.smartdine.com/docs/{service_name}",
            "runbook": f"https://portal.smartdine.com/runbooks/{service_name}",
            "dashboard": f"https://grafana.smartdine.com/d/{service_name}",
            "pagerduty": f"https://pagerduty.com/services/{service_name}",
        },
        "lesson": "24 - Internal Developer Platform Design",
    })


@app.route("/idp/provision", methods=["POST"])
def idp_provision():
    """Self-service resource provisioning"""
    API_REQUESTS.labels(endpoint="/idp/provision").inc()
    data = request.json or {}

    resource_type = data.get("type", "database")
    name = data.get("name", f"my-{resource_type}")
    team = data.get("team", "ordering-team")
    size = data.get("size", "small")

    start_time = time.time()

    size_configs = {
        "small": {"instance": "db.t3.small", "storage_gb": 20, "monthly_cost": 35},
        "medium": {"instance": "db.t3.medium", "storage_gb": 100, "monthly_cost": 87},
        "large": {"instance": "db.m5.large", "storage_gb": 500, "monthly_cost": 250},
    }
    config = size_configs.get(size, size_configs["small"])

    provision_time_seconds = random.uniform(180, 360)

    provision_result = {
        "id": f"PROV-{len(provision_requests)+1:04d}",
        "resource_type": resource_type,
        "name": name,
        "team": team,
        "size": size,
        "config": {
            "instance_type": config["instance"],
            "storage_gb": config["storage_gb"],
            "encrypted": True,
            "backup_enabled": True,
            "backup_retention_days": 7,
            "monitoring_enabled": True,
            "security_group": f"sg-{name}-{team}",
        },
        "monthly_cost_estimate": config["monthly_cost"],
        "provision_time_seconds": round(provision_time_seconds, 1),
        "provision_time_display": f"{round(provision_time_seconds/60, 1)} minutes",
        "status": "PROVISIONED",
        "connection_string": f"postgresql://{name}.internal.smartdine.com:5432/{name}",
        "credentials": f"vault://databases/{name}",
        "automated_setup": [
            "Encryption enabled (AES-256)",
            "Automatic backups (7-day retention)",
            "Monitoring dashboard created",
            "Security group configured",
            "Connection pooler enabled",
            "Alerts configured (CPU > 80%, storage > 90%)",
        ],
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    provision_requests.append(provision_result)
    RESOURCE_PROVISION_TIME.observe(provision_time_seconds)
    SELF_SERVICE_RATE.set(round(random.uniform(80, 95), 1))

    return jsonify({
        "provision_result": provision_result,
        "comparison": {
            "traditional": "5-7 days (submit ticket, wait for triage, wait for approval, wait for provisioning)",
            "self_service": f"{round(provision_time_seconds/60,1)} minutes (click, configure, done)",
            "improvement": "1,440x faster",
        },
        "lesson": "24 - Internal Developer Platform Design",
    })


@app.route("/idp/create-service", methods=["POST"])
def idp_create_service():
    """Create new service from template"""
    API_REQUESTS.labels(endpoint="/idp/create-service").inc()
    data = request.json or {}

    service_name = data.get("name", "new-service")
    template_id = data.get("template", "web-api-go")
    owner_team = data.get("team", "platform-team")

    template = SERVICE_TEMPLATES.get(template_id)
    if not template:
        return jsonify({"error": f"Template '{template_id}' not found", "available": list(SERVICE_TEMPLATES.keys())}), 400

    new_service = {
        "name": service_name,
        "owner": owner_team,
        "type": template["type"],
        "language": template["language"],
        "lifecycle": "development",
        "dependencies": [],
        "health": "HEALTHY",
        "deploy_count_30d": 0,
        "last_deploy": None,
        "in_catalog": True,
    }
    service_catalog[service_name] = new_service
    CATALOG_SERVICES.set(len(service_catalog))

    gitops_applications[service_name] = {
        "name": service_name,
        "sync_status": "Synced",
        "health": "Progressing",
        "revision": f"init{random.randint(100,999)}",
        "last_sync": datetime.utcnow().isoformat() + "Z",
        "auto_sync": True,
        "self_heal": True,
        "namespace": "development",
        "version": "v0.1.0",
    }

    return jsonify({
        "created_service": {
            "name": service_name,
            "template_used": template_id,
            "owner": owner_team,
            "repository": f"https://github.com/smartdine/{service_name}",
            "generated_files": template["includes"],
            "setup_time_minutes": template["setup_time_minutes"],
            "status": "CREATED",
        },
        "next_steps": [
            f"cd services/{service_name}",
            "make run (start locally)",
            "git push (deploy to staging)",
        ],
        "comparison": {
            "traditional": "3-5 days (start from scratch, manual CI/CD, manual K8s manifests)",
            "template": f"{template['setup_time_minutes']} minutes (everything pre-configured)",
            "improvement": "576x faster",
        },
        "lesson": "24 - Internal Developer Platform Design",
    })


@app.route("/idp/portal/stats", methods=["GET"])
def idp_portal_stats():
    """Get developer portal usage statistics"""
    API_REQUESTS.labels(endpoint="/idp/portal/stats").inc()

    parallel = DEVEX_CONFIG["ci_pipeline_parallel_jobs"]
    if parallel >= 4:
        dau = random.randint(65, 78)
        self_service = round(random.uniform(85, 95), 1)
        template_adoption = round(random.uniform(88, 97), 1)
    else:
        dau = random.randint(8, 15)
        self_service = round(random.uniform(12, 20), 1)
        template_adoption = round(random.uniform(18, 28), 1)

    PORTAL_DAU.set(dau)
    SELF_SERVICE_RATE.set(self_service)
    TEMPLATE_ADOPTION.set(template_adoption)

    return jsonify({
        "portal_stats": {
            "name": IDP_CONFIG["portal_name"],
            "daily_active_users": dau,
            "total_engineers": 80,
            "dau_percentage": round(dau / 80 * 100, 1),
            "self_service_usage_pct": self_service,
            "template_adoption_pct": template_adoption,
            "services_in_catalog": len(service_catalog),
            "provision_requests_today": len(provision_requests),
            "top_actions": [
                {"action": "Service creation", "count": random.randint(3, 8)},
                {"action": "Database provisioning", "count": random.randint(2, 6)},
                {"action": "Documentation search", "count": random.randint(20, 50)},
                {"action": "Service dependency lookup", "count": random.randint(10, 30)},
            ],
        },
        "lesson": "24 - Internal Developer Platform Design",
    })


# LESSON 25: GITOPS & PROGRESSIVE DELIVERY

@app.route("/gitops/applications", methods=["GET"])
def gitops_list_apps():
    """List all GitOps-managed applications"""
    API_REQUESTS.labels(endpoint="/gitops/applications").inc()

    apps = []
    for name, app_data in gitops_applications.items():
        apps.append(app_data)

    synced = sum(1 for a in apps if a["sync_status"] == "Synced")
    GITOPS_SYNC_STATUS.set(1.0 if synced == len(apps) else 0.0)

    return jsonify({
        "gitops": {
            "controller": "ArgoCD",
            "total_applications": len(apps),
            "synced": synced,
            "out_of_sync": len(apps) - synced,
            "sync_interval": f"{GITOPS_CONFIG['sync_interval_seconds']}s",
            "auto_sync": GITOPS_CONFIG["auto_sync_enabled"],
            "self_heal": GITOPS_CONFIG["self_heal_enabled"],
            "applications": apps,
        },
        "gitops_principles": [
            "Declarative: Desired state in YAML manifests",
            "Versioned: All changes in Git history",
            "Pulled: ArgoCD pulls changes (not pushed)",
            "Reconciled: Continuously ensures actual = desired",
        ],
        "lesson": "25 - GitOps & Progressive Delivery",
    })


@app.route("/gitops/sync/<service_name>", methods=["POST"])
def gitops_sync(service_name):
    """Trigger sync for a GitOps application"""
    API_REQUESTS.labels(endpoint="/gitops/sync").inc()

    app_data = gitops_applications.get(service_name)
    if not app_data:
        return jsonify({"error": f"Application '{service_name}' not found"}), 404

    old_revision = app_data["revision"]
    new_revision = f"rev{random.randint(1000,9999)}"

    app_data["revision"] = new_revision
    app_data["last_sync"] = datetime.utcnow().isoformat() + "Z"
    app_data["sync_status"] = "Synced"
    app_data["health"] = "Healthy"

    DRIFT_CORRECTIONS.inc()

    return jsonify({
        "sync_result": {
            "application": service_name,
            "previous_revision": old_revision,
            "new_revision": new_revision,
            "sync_status": "Synced",
            "health": "Healthy",
            "resources_updated": random.randint(2, 8),
            "duration_seconds": round(random.uniform(5, 25), 1),
        },
        "lesson": "25 - GitOps & Progressive Delivery",
    })


@app.route("/gitops/drift", methods=["POST"])
def gitops_drift():
    """Simulate drift detection and correction"""
    API_REQUESTS.labels(endpoint="/gitops/drift").inc()
    data = request.json or {}

    service_name = data.get("service", "order-api")
    drift_type = data.get("drift_type", "replica_count")

    app_data = gitops_applications.get(service_name)
    if not app_data:
        return jsonify({"error": f"Application '{service_name}' not found"}), 404

    drift_scenarios = {
        "replica_count": {
            "description": "Someone manually scaled replicas with kubectl",
            "expected": "3 replicas (from Git manifest)",
            "actual": "8 replicas (manual kubectl scale)",
            "correction": "ArgoCD reverted to 3 replicas within 3 minutes",
            "command_used": "kubectl scale deployment order-api --replicas=8",
        },
        "env_variable": {
            "description": "Environment variable changed directly in cluster",
            "expected": "LOG_LEVEL=info (from Git manifest)",
            "actual": "LOG_LEVEL=debug (manual kubectl edit)",
            "correction": "ArgoCD reverted to LOG_LEVEL=info within 3 minutes",
            "command_used": "kubectl edit deployment order-api",
        },
        "resource_deleted": {
            "description": "ConfigMap accidentally deleted",
            "expected": "ConfigMap present (in Git)",
            "actual": "ConfigMap missing (manually deleted)",
            "correction": "ArgoCD recreated ConfigMap within 3 minutes",
            "command_used": "kubectl delete configmap order-api-config",
        },
    }

    scenario = drift_scenarios.get(drift_type, drift_scenarios["replica_count"])

    self_heal = GITOPS_CONFIG["self_heal_enabled"]
    correction_time = random.uniform(30, 180) if self_heal else None

    result = {
        "id": f"DRIFT-{len(drift_events)+1:04d}",
        "service": service_name,
        "drift_type": drift_type,
        "scenario": scenario,
        "self_heal_enabled": self_heal,
        "auto_corrected": self_heal,
        "correction_time_seconds": round(correction_time, 1) if correction_time else None,
        "sync_status_before": "OutOfSync",
        "sync_status_after": "Synced" if self_heal else "OutOfSync",
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    drift_events.append(result)

    if self_heal:
        DRIFT_CORRECTIONS.inc()
        app_data["sync_status"] = "Synced"

    return jsonify({
        "drift_detection": result,
        "traditional_approach": "Manual drift goes unnoticed for days or weeks",
        "gitops_approach": f"Drift detected and corrected in {round(correction_time,1)}s" if self_heal else "Drift detected, manual intervention needed",
        "lesson": "25 - GitOps & Progressive Delivery",
    })


@app.route("/gitops/canary", methods=["POST"])
def gitops_canary():
    """Execute canary deployment with progressive traffic shifting"""
    API_REQUESTS.labels(endpoint="/gitops/canary").inc()
    data = request.json or {}

    service_name = data.get("service", "order-api")
    new_version = data.get("version", "v2.0.0")
    simulate_failure = data.get("simulate_failure", False)

    initial_weight = GITOPS_CONFIG["canary_initial_weight"]
    steps = GITOPS_CONFIG["canary_steps"]
    error_threshold = GITOPS_CONFIG["rollback_error_threshold"]

    rollout_phases = []
    rolled_back = False

    for i, weight in enumerate(steps):
        if weight < initial_weight:
            continue

        if simulate_failure and weight >= 25:
            error_rate = round(random.uniform(0.08, 0.15), 3)
            p99_latency = round(random.uniform(600, 1200), 1)
            phase_result = "FAILED"
            rolled_back = True
        else:
            error_rate = round(random.uniform(0.005, 0.025), 3)
            p99_latency = round(random.uniform(50, 150), 1)
            phase_result = "PASSED"

        phase = {
            "step": i + 1,
            "weight_percent": weight,
            "duration_minutes": 10 + (i * 5),
            "metrics": {
                "error_rate": error_rate,
                "error_threshold": error_threshold,
                "p99_latency_ms": p99_latency,
                "latency_threshold_ms": GITOPS_CONFIG["rollback_latency_threshold_ms"],
                "requests_served": random.randint(500, 5000),
                "success_rate": round(1 - error_rate, 3),
            },
            "analysis_result": phase_result,
        }
        rollout_phases.append(phase)

        if rolled_back:
            break

    if rolled_back:
        ROLLBACK_COUNT.labels(reason="canary_failure").inc()
        final_status = "ROLLED_BACK"
        CANARY_WEIGHT.set(0)
    else:
        final_status = "COMPLETED"
        CANARY_WEIGHT.set(100)
        app_data = gitops_applications.get(service_name)
        if app_data:
            app_data["version"] = new_version

    rollout = {
        "id": f"CANARY-{len(canary_rollouts)+1:04d}",
        "service": service_name,
        "current_version": gitops_applications.get(service_name, {}).get("version", "v1.0.0"),
        "target_version": new_version,
        "initial_weight": initial_weight,
        "phases": rollout_phases,
        "final_status": final_status,
        "total_duration_minutes": sum(p["duration_minutes"] for p in rollout_phases),
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    canary_rollouts.append(rollout)
    deployment_history.append(rollout)

    return jsonify({
        "canary_rollout": rollout,
        "progressive_delivery": {
            "strategy": f"Canary: {' -> '.join(str(w)+'%' for w in steps)}",
            "initial_weight": f"{initial_weight}%",
            "auto_rollback": f"Error rate > {error_threshold*100}% or latency > {GITOPS_CONFIG['rollback_latency_threshold_ms']}ms",
        },
        "comparison": {
            "traditional": "Deploy 100% at once, rollback takes 4 hours",
            "canary": f"Gradual rollout starting at {initial_weight}%, auto-rollback in seconds",
        },
        "lesson": "25 - GitOps & Progressive Delivery",
    })


@app.route("/gitops/promote", methods=["POST"])
def gitops_promote():
    """Promote service through environments"""
    API_REQUESTS.labels(endpoint="/gitops/promote").inc()
    data = request.json or {}

    service_name = data.get("service", "order-api")
    from_env = data.get("from", "dev")
    to_env = data.get("to", "staging")

    gates = GITOPS_CONFIG["promotion_gates"]
    from_idx = gates.index(from_env) if from_env in gates else 0
    to_idx = gates.index(to_env) if to_env in gates else 1

    checks = [
        {"check": "All tests passing", "result": "PASS"},
        {"check": "Security scan clean", "result": "PASS"},
        {"check": "Performance baseline met", "result": "PASS"},
    ]
    if to_env == "production":
        checks.append({"check": "Change approval (2 reviewers)", "result": "PASS"})
        checks.append({"check": "Canary analysis passed", "result": "PASS"})

    return jsonify({
        "promotion": {
            "service": service_name,
            "from_environment": from_env,
            "to_environment": to_env,
            "promotion_gates": checks,
            "all_gates_passed": True,
            "status": "PROMOTED",
            "git_commit": f"Merge PR #{random.randint(100,999)}: Promote {service_name} {from_env} -> {to_env}",
        },
        "pipeline": " -> ".join(gates),
        "lesson": "25 - GitOps & Progressive Delivery",
    })


# LESSON 26: SERVICE MESH & API GATEWAY OPERATIONS

@app.route("/mesh/topology", methods=["GET"])
def mesh_topology_view():
    """View service mesh topology"""
    API_REQUESTS.labels(endpoint="/mesh/topology").inc()

    services = []
    total_rps = 0
    for name, svc in MESH_SERVICES.items():
        svc_copy = dict(svc)
        svc_copy["rps"] = random.randint(50, 300)
        svc_copy["success_rate"] = round(random.uniform(0.97, 0.999), 4)
        svc_copy["p50_latency_ms"] = round(random.uniform(5, 30), 1)
        svc_copy["p99_latency_ms"] = round(random.uniform(50, 200), 1)
        total_rps += svc_copy["rps"]
        services.append(svc_copy)

    REQUEST_SUCCESS_RATE.set(round(sum(s["success_rate"] for s in services) / len(services), 4))
    MTLS_CONNECTIONS.set(sum(s["instances"] for s in services) * 3)

    return jsonify({
        "mesh": {
            "type": "Istio",
            "total_services": len(services),
            "total_rps": total_rps,
            "mtls_mode": MESH_CONFIG["mtls_mode"],
            "services": services,
        },
        "traffic_patterns": {
            "north_south": {
                "description": "External -> Internal (through API Gateway)",
                "components": ["Authentication", "Rate limiting", "Request routing", "Protocol translation"],
            },
            "east_west": {
                "description": "Internal <-> Internal (through service mesh sidecars)",
                "components": ["mTLS encryption", "Load balancing", "Retries", "Circuit breaking", "Tracing"],
            },
        },
        "lesson": "26 - Service Mesh & API Gateway Operations",
    })


@app.route("/mesh/mtls", methods=["GET"])
def mesh_mtls_status():
    """View mTLS status across the mesh"""
    API_REQUESTS.labels(endpoint="/mesh/mtls").inc()

    mtls_mode = MESH_CONFIG["mtls_mode"]
    services_status = []
    for name, svc in MESH_SERVICES.items():
        services_status.append({
            "service": name,
            "mtls_status": mtls_mode,
            "certificate_valid": True,
            "certificate_expiry": (datetime.utcnow() + timedelta(days=random.randint(20, 80))).isoformat(),
            "certificate_rotation": "automatic",
            "last_rotation": (datetime.utcnow() - timedelta(days=random.randint(1, 30))).isoformat(),
        })

    return jsonify({
        "mtls": {
            "mode": mtls_mode,
            "total_services": len(services_status),
            "all_encrypted": all(s["mtls_status"] == "STRICT" for s in services_status),
            "services": services_status,
            "flow": [
                "1. Service A makes HTTP request",
                "2. Sidecar intercepts and upgrades to mTLS",
                "3. Encrypted request sent to Service B's sidecar",
                "4. Service B's sidecar verifies certificate",
                "5. Decrypts and forwards to Service B",
                "6. Response follows reverse path",
            ],
        },
        "comparison": {
            "without_mesh": "Plaintext communication, any service can call any service, zero trust impossible",
            "with_mesh": "All traffic encrypted, mutual authentication, automatic certificate rotation, zero code changes",
        },
        "lesson": "26 - Service Mesh & API Gateway Operations",
    })


@app.route("/mesh/circuit-breaker", methods=["POST"])
def mesh_circuit_breaker():
    """Simulate circuit breaker behavior"""
    API_REQUESTS.labels(endpoint="/mesh/circuit-breaker").inc()
    data = request.json or {}

    service_name = data.get("service", "payment-api")
    simulate_failure = data.get("simulate_failure", False)

    threshold = MESH_CONFIG["circuit_breaker_consecutive_errors"]
    ejection_time = MESH_CONFIG["circuit_breaker_ejection_seconds"]

    if simulate_failure:
        requests_log = []
        for i in range(6):
            if i < threshold:
                requests_log.append({
                    "request": i + 1,
                    "status": "FAILED (500)",
                    "latency_ms": round(random.uniform(2000, 5000), 1),
                    "circuit_state": "CLOSED",
                })
            elif i == threshold:
                requests_log.append({
                    "request": i + 1,
                    "status": "CIRCUIT_OPEN",
                    "latency_ms": 1,
                    "circuit_state": "OPEN",
                    "note": f"Circuit opened after {threshold} consecutive errors",
                })
            else:
                requests_log.append({
                    "request": i + 1,
                    "status": "REJECTED (circuit open)",
                    "latency_ms": 0.5,
                    "circuit_state": "OPEN",
                    "note": "Request rejected immediately (fail-fast)",
                })

        circuit_breaker_state[service_name] = "OPEN"
        CIRCUIT_BREAKER_OPEN.set(sum(1 for s in circuit_breaker_state.values() if s == "OPEN"))

        result = {
            "service": service_name,
            "circuit_state": "OPEN",
            "consecutive_errors": threshold,
            "ejection_time_seconds": ejection_time,
            "recovery_plan": f"Half-open after {ejection_time}s, test with 1 request",
            "requests": requests_log,
        }
    else:
        circuit_breaker_state[service_name] = "CLOSED"
        CIRCUIT_BREAKER_OPEN.set(sum(1 for s in circuit_breaker_state.values() if s == "OPEN"))

        result = {
            "service": service_name,
            "circuit_state": "CLOSED",
            "consecutive_errors": 0,
            "requests": [
                {"request": i + 1, "status": "SUCCESS (200)", "latency_ms": round(random.uniform(5, 50), 1), "circuit_state": "CLOSED"}
                for i in range(5)
            ],
        }

    return jsonify({
        "circuit_breaker": result,
        "config": {
            "consecutive_errors_threshold": threshold,
            "ejection_time_seconds": ejection_time,
            "max_ejection_percent": 50,
        },
        "without_circuit_breaker": {
            "scenario": "Service B slow -> Service A retries endlessly -> Service A overwhelmed -> Cascading failure -> Multiple services down -> MTTR: 2 hours",
        },
        "with_circuit_breaker": {
            "scenario": f"Service B fails {threshold}x -> Circuit opens -> Requests fail fast -> Only Service B affected -> MTTR: 5 minutes",
            "improvement": "24x faster recovery",
        },
        "lesson": "26 - Service Mesh & API Gateway Operations",
    })


@app.route("/mesh/trace", methods=["POST"])
def mesh_trace():
    """Generate distributed trace for a request"""
    API_REQUESTS.labels(endpoint="/mesh/trace").inc()
    data = request.json or {}

    request_type = data.get("type", "user_login")

    trace_templates = {
        "user_login": {
            "name": "User Login Request",
            "spans": [
                {"service": "api-gateway", "operation": "authenticate", "duration_ms": 2},
                {"service": "auth-service", "operation": "validate_token", "duration_ms": 30},
                {"service": "auth-service", "operation": "query_user_db", "duration_ms": 20},
                {"service": "notification-service", "operation": "send_login_alert", "duration_ms": 15},
            ],
        },
        "place_order": {
            "name": "Place Order Request",
            "spans": [
                {"service": "api-gateway", "operation": "route_request", "duration_ms": 2},
                {"service": "order-api", "operation": "create_order", "duration_ms": 45},
                {"service": "menu-service", "operation": "validate_items", "duration_ms": 12},
                {"service": "payment-api", "operation": "process_payment", "duration_ms": 80},
                {"service": "auth-service", "operation": "verify_payment_auth", "duration_ms": 15},
                {"service": "kitchen-display", "operation": "send_to_kitchen", "duration_ms": 8},
                {"service": "notification-service", "operation": "order_confirmation", "duration_ms": 10},
            ],
        },
        "check_delivery": {
            "name": "Check Delivery Status",
            "spans": [
                {"service": "api-gateway", "operation": "route_request", "duration_ms": 2},
                {"service": "delivery-tracker", "operation": "get_status", "duration_ms": 25},
                {"service": "order-api", "operation": "get_order_details", "duration_ms": 18},
            ],
        },
    }

    template = trace_templates.get(request_type, trace_templates["user_login"])
    trace_id = f"trace-{hashlib.md5(str(time.time()).encode()).hexdigest()[:16]}"

    spans = []
    parent_start = 0
    for i, span_template in enumerate(template["spans"]):
        jitter = random.uniform(0.8, 1.3)
        duration = round(span_template["duration_ms"] * jitter, 1)
        span = {
            "span_id": f"span-{i+1:02d}",
            "service": span_template["service"],
            "operation": span_template["operation"],
            "duration_ms": duration,
            "start_offset_ms": round(parent_start, 1),
            "status": "OK",
        }
        spans.append(span)
        parent_start += duration * 0.3

    total_latency = round(max(s["start_offset_ms"] + s["duration_ms"] for s in spans), 1)
    bottleneck = max(spans, key=lambda s: s["duration_ms"])

    for s in spans:
        MESH_LATENCY.observe(s["duration_ms"])

    trace_result = {
        "trace_id": trace_id,
        "request_type": template["name"],
        "total_latency_ms": total_latency,
        "span_count": len(spans),
        "spans": spans,
        "bottleneck": {
            "service": bottleneck["service"],
            "operation": bottleneck["operation"],
            "duration_ms": bottleneck["duration_ms"],
            "recommendation": f"Optimize {bottleneck['service']}.{bottleneck['operation']} (highest latency contributor)",
        },
    }
    trace_store.append(trace_result)

    return jsonify({
        "trace": trace_result,
        "without_tracing": "Can't see where time is spent, debugging takes hours",
        "with_tracing": f"Instantly see {bottleneck['service']} is the bottleneck ({bottleneck['duration_ms']}ms)",
        "lesson": "26 - Service Mesh & API Gateway Operations",
    })


@app.route("/mesh/gateway", methods=["GET"])
def mesh_api_gateway():
    """View API gateway configuration and stats"""
    API_REQUESTS.labels(endpoint="/mesh/gateway").inc()

    return jsonify({
        "api_gateway": {
            "type": "Istio Ingress Gateway",
            "role": "North-South traffic management",
            "features": {
                "authentication": {"enabled": True, "method": "JWT + OAuth2"},
                "rate_limiting": {
                    "enabled": True,
                    "limit": f"{MESH_CONFIG['rate_limit_per_minute']} requests/minute",
                    "burst": 50,
                },
                "routing": {
                    "rules": [
                        {"path": "/api/orders/*", "service": "order-api", "weight": 100},
                        {"path": "/api/payments/*", "service": "payment-api", "weight": 100},
                        {"path": "/api/menu/*", "service": "menu-service", "weight": 100},
                        {"path": "/api/delivery/*", "service": "delivery-tracker", "weight": 100},
                    ],
                },
                "load_balancing": MESH_CONFIG["load_balancing"],
                "tls_termination": True,
            },
            "stats": {
                "total_requests_1h": random.randint(10000, 50000),
                "requests_blocked": random.randint(10, 100),
                "rate_limited": random.randint(5, 50),
                "avg_latency_ms": round(random.uniform(2, 10), 1),
            },
        },
        "lesson": "26 - Service Mesh & API Gateway Operations",
    })


# LESSON 27: INFRASTRUCTURE AS CODE 2.0

@app.route("/iac/modules", methods=["GET"])
def iac_list_modules():
    """List all IaC modules"""
    API_REQUESTS.labels(endpoint="/iac/modules").inc()

    modules = []
    total_cost = 0
    for name, mod in iac_modules.items():
        modules.append(mod)
        total_cost += mod["monthly_cost"]

    INFRA_COST_MONTHLY.set(total_cost)

    return jsonify({
        "iac": {
            "tool": "Terraform",
            "total_modules": len(modules),
            "total_monthly_cost": total_cost,
            "all_compliant": all(m["compliant"] for m in modules),
            "modules": modules,
        },
        "benefit": "Infrastructure defined in code: reproducible, version-controlled, testable",
        "lesson": "27 - Infrastructure as Code 2.0",
    })


@app.route("/iac/plan", methods=["POST"])
def iac_plan():
    """Run terraform plan simulation"""
    API_REQUESTS.labels(endpoint="/iac/plan").inc()
    data = request.json or {}

    module_name = data.get("module", "database-postgresql")
    changes = data.get("changes", {})

    mod = iac_modules.get(module_name)
    if not mod:
        return jsonify({"error": f"Module '{module_name}' not found", "available": list(iac_modules.keys())}), 404

    planned_changes = []
    cost_change = 0

    if changes:
        for key, new_value in changes.items():
            old_value = mod["config"].get(key)
            if old_value is not None and old_value != new_value:
                planned_changes.append({
                    "resource": mod["resource_type"],
                    "attribute": key,
                    "old_value": old_value,
                    "new_value": new_value,
                    "action": "update",
                })
    else:
        planned_changes.append({
            "resource": mod["resource_type"],
            "attribute": "tags",
            "old_value": {},
            "new_value": {"environment": "production", "team": "platform"},
            "action": "update",
        })

    plan_result = {
        "id": f"PLAN-{len(iac_applies)+1:04d}",
        "module": module_name,
        "planned_changes": planned_changes,
        "resources_to_add": 0,
        "resources_to_change": len(planned_changes),
        "resources_to_destroy": 0,
        "cost_estimate": {
            "current_monthly": mod["monthly_cost"],
            "projected_monthly": mod["monthly_cost"] + cost_change,
            "change": cost_change,
        },
        "policy_check": {
            "passed": True,
            "policies_evaluated": 5,
            "violations": 0,
        },
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }

    return jsonify({
        "plan": plan_result,
        "workflow": "1. Developer writes code -> 2. PR opened -> 3. terraform plan (this) -> 4. Review -> 5. Merge -> 6. terraform apply",
        "lesson": "27 - Infrastructure as Code 2.0",
    })


@app.route("/iac/apply", methods=["POST"])
def iac_apply():
    """Run terraform apply simulation"""
    API_REQUESTS.labels(endpoint="/iac/apply").inc()
    data = request.json or {}

    module_name = data.get("module", "database-postgresql")
    mod = iac_modules.get(module_name)
    if not mod:
        return jsonify({"error": f"Module '{module_name}' not found"}), 404

    success = random.random() < 0.95
    apply_time = round(random.uniform(30, 180), 1)

    if success:
        IAC_APPLY_SUCCESS.labels(result="success").inc()
        mod["last_apply"] = datetime.utcnow().isoformat() + "Z"
        mod["state"] = "applied"
        status = "SUCCESS"
    else:
        IAC_APPLY_SUCCESS.labels(result="failure").inc()
        status = "FAILED"

    apply_result = {
        "id": f"APPLY-{len(iac_applies)+1:04d}",
        "module": module_name,
        "status": status,
        "duration_seconds": apply_time,
        "resources_created": random.randint(0, 2) if success else 0,
        "resources_updated": random.randint(1, 3) if success else 0,
        "resources_destroyed": 0,
        "state_updated": success,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    iac_applies.append(apply_result)

    return jsonify({
        "apply": apply_result,
        "comparison": {
            "manual_provisioning": "5-9 weeks, error-prone, inconsistent",
            "iac": f"{apply_time}s, automated, reproducible",
        },
        "lesson": "27 - Infrastructure as Code 2.0",
    })


@app.route("/iac/policy-check", methods=["POST"])
def iac_policy_check():
    """Run OPA policy validation"""
    API_REQUESTS.labels(endpoint="/iac/policy-check").inc()
    data = request.json or {}

    module_name = data.get("module", "database-postgresql")
    simulate_violation = data.get("simulate_violation", False)

    mod = iac_modules.get(module_name)
    if not mod:
        return jsonify({"error": f"Module '{module_name}' not found"}), 404

    policies = [
        {
            "name": "encryption_required",
            "description": "All data must be encrypted at rest",
            "result": "PASS",
            "details": f"encryption={mod['config'].get('encrypted', mod['config'].get('encryption', True))}",
        },
        {
            "name": "approved_instance_types",
            "description": "Only approved instance types allowed",
            "result": "PASS",
            "details": f"instance={mod['config'].get('instance_class', mod['config'].get('node_type', 'approved'))}",
        },
        {
            "name": "backup_retention",
            "description": f"Backup retention >= {IAC_CONFIG['backup_retention_days']} days",
            "result": "PASS",
            "details": f"retention={mod['config'].get('backup_retention_days', 30)} days",
        },
        {
            "name": "cost_limit",
            "description": f"Monthly cost <= ${IAC_CONFIG['cost_limit_monthly']}",
            "result": "PASS",
            "details": f"cost=${mod['monthly_cost']}/month",
        },
        {
            "name": "tagging_required",
            "description": "All resources must have team and environment tags",
            "result": "PASS",
            "details": "tags present",
        },
    ]

    if simulate_violation:
        policies[0]["result"] = "VIOLATION"
        policies[0]["details"] = "encryption=false (REQUIRED: true)"
        policies[2]["result"] = "VIOLATION"
        policies[2]["details"] = f"retention=7 days (REQUIRED: >= {IAC_CONFIG['backup_retention_days']})"
        POLICY_VIOLATIONS.labels(policy="encryption_required").inc()
        POLICY_VIOLATIONS.labels(policy="backup_retention").inc()

    passed = sum(1 for p in policies if p["result"] == "PASS")
    violations = [p for p in policies if p["result"] == "VIOLATION"]

    check_result = {
        "module": module_name,
        "total_policies": len(policies),
        "passed": passed,
        "violations": len(violations),
        "enforcement": IAC_CONFIG["policy_enforcement"],
        "blocked": len(violations) > 0 and IAC_CONFIG["policy_enforcement"] == "mandatory",
        "policies": policies,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    policy_checks.append(check_result)

    return jsonify({
        "policy_check": check_result,
        "remediation": [
            {
                "violation": v["name"],
                "fix": f"Update {module_name} config to satisfy: {v['description']}",
            }
            for v in violations
        ] if violations else "No violations found",
        "lesson": "27 - Infrastructure as Code 2.0",
    })


@app.route("/iac/drift-detect", methods=["POST"])
def iac_drift_detect():
    """Run infrastructure drift detection"""
    API_REQUESTS.labels(endpoint="/iac/drift-detect").inc()
    data = request.json or {}

    module_name = data.get("module", "database-postgresql")
    simulate_drift = data.get("simulate_drift", False)

    mod = iac_modules.get(module_name)
    if not mod:
        return jsonify({"error": f"Module '{module_name}' not found"}), 404

    drift_interval = IAC_CONFIG["drift_check_interval_minutes"]

    if simulate_drift:
        drift_details = {
            "resource": mod["resource_type"],
            "attribute": "backup_retention_period",
            "expected": f"{mod['config'].get('backup_retention_days', 30)} days (in code)",
            "actual": "7 days (in AWS)",
            "cause": "Manual console change by unknown user",
            "severity": "HIGH",
        }

        auto_remediate = IAC_CONFIG["auto_remediate_minor_drift"]
        action = "AUTO_REMEDIATED" if auto_remediate else "ALERT_SENT"

        DRIFT_INCIDENTS.labels(severity="high").inc()
        mod["drift_status"] = "remediated" if auto_remediate else "drifted"

        drift_result = {
            "id": f"IAC-DRIFT-{len(drift_events)+1:04d}",
            "module": module_name,
            "drift_detected": True,
            "drift_details": drift_details,
            "check_interval": f"{drift_interval} minutes",
            "action_taken": action,
            "auto_remediate": auto_remediate,
            "slack_alert": {
                "title": "Infrastructure Drift Detected",
                "environment": "production",
                "resource": mod["resource_type"],
                "expected": drift_details["expected"],
                "actual": drift_details["actual"],
                "severity": "HIGH",
            },
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
    else:
        mod["drift_status"] = "clean"
        drift_result = {
            "id": f"IAC-DRIFT-{len(drift_events)+1:04d}",
            "module": module_name,
            "drift_detected": False,
            "check_interval": f"{drift_interval} minutes",
            "message": "No drift detected. Actual state matches code.",
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }

    drift_events.append(drift_result)

    return jsonify({
        "drift_detection": drift_result,
        "traditional": "Manual drift goes unnoticed for weeks, causes outages",
        "iac_approach": f"Automated checks every {drift_interval} minutes, auto-remediation for minor drift",
        "lesson": "27 - Infrastructure as Code 2.0",
    })


@app.route("/iac/cost-estimate", methods=["GET"])
def iac_cost_estimate():
    """Get infrastructure cost estimate (Infracost-style)"""
    API_REQUESTS.labels(endpoint="/iac/cost-estimate").inc()

    breakdown = []
    total_monthly = 0
    for name, mod in iac_modules.items():
        breakdown.append({
            "module": name,
            "resource_type": mod["resource_type"],
            "monthly_cost": mod["monthly_cost"],
            "annual_cost": round(mod["monthly_cost"] * 12, 2),
        })
        total_monthly += mod["monthly_cost"]

    INFRA_COST_MONTHLY.set(total_monthly)

    return jsonify({
        "cost_estimate": {
            "tool": "Infracost",
            "total_monthly": total_monthly,
            "total_annual": round(total_monthly * 12, 2),
            "budget_limit": IAC_CONFIG["cost_limit_monthly"],
            "within_budget": total_monthly <= IAC_CONFIG["cost_limit_monthly"],
            "utilization_pct": round(total_monthly / IAC_CONFIG["cost_limit_monthly"] * 100, 1),
            "breakdown": breakdown,
        },
        "benefit": "Know exact costs BEFORE deploying (no surprises)",
        "comparison": {
            "without_infracost": "Cost surprises: budget $50K, actual $80K (60% over)",
            "with_infracost": f"Cost known: ${total_monthly}/month, {round(total_monthly/IAC_CONFIG['cost_limit_monthly']*100,1)}% of budget",
        },
        "lesson": "27 - Infrastructure as Code 2.0",
    })


# ROI SUMMARY

@app.route("/roi", methods=["GET"])
def roi_summary():
    """Module 5 combined ROI summary"""
    API_REQUESTS.labels(endpoint="/roi").inc()

    parallel = DEVEX_CONFIG["ci_pipeline_parallel_jobs"]

    return jsonify({
        "roi_summary": {
            "module": "Module 5: Platform Engineering & Advanced Automation",
            "lessons": {
                "lesson_23_devex": {
                    "investment": "$1.8M/year (8 platform engineers + tools)",
                    "returns": "$25M/year (toil reduction + velocity + retention)",
                    "roi": "1,289%",
                    "payback": "26 days",
                    "key_metric": f"CI build time: {'12 min' if parallel >= 4 else '45 min'} (target: 12 min)",
                },
                "lesson_24_idp": {
                    "investment": "$800K (6 months of development)",
                    "returns": "$15M/year (self-service + reduced tickets)",
                    "roi": "1,775%",
                    "payback": "19 days",
                    "key_metric": f"Self-service rate: {round(random.uniform(85,95),1) if parallel >= 4 else round(random.uniform(12,20),1)}%",
                },
                "lesson_25_gitops": {
                    "investment": "$450K/year",
                    "returns": "$4.8M/year (velocity + reduced MTTR)",
                    "roi": "967%",
                    "payback": "38 days",
                    "key_metric": f"Deploy frequency: {round(random.uniform(12,20),1) if parallel >= 4 else 0.4}/day",
                },
                "lesson_26_mesh": {
                    "investment": "$350K/year",
                    "returns": "$3.5M/year (incident reduction + observability)",
                    "roi": "900%",
                    "payback": "41 days",
                    "key_metric": "Network incidents: -73%",
                },
                "lesson_27_iac": {
                    "investment": "$500K/year",
                    "returns": "$7.9M/year (speed + cost control + compliance)",
                    "roi": "1,480%",
                    "payback": "23 days",
                    "key_metric": "Provisioning: 48 hours (was 9 weeks)",
                },
            },
            "combined": {
                "total_investment": "$3.9M/year",
                "total_returns": "$56.2M/year",
                "combined_roi": "1,341%",
                "average_payback": "29 days",
            },
            "current_ci_parallel_jobs": parallel,
        },
        "lesson": "Module 5 Summary",
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7000))
    app.run(host="0.0.0.0", port=port, debug=False)
