#!/usr/bin/env bash
set -euo pipefail

BASE="http://localhost:7000"
PASS=0
FAIL=0

check() {
  local name="$1" url="$2" method="${3:-GET}" body="${4:-}"
  if [ "$method" = "POST" ] && [ -n "$body" ]; then
    resp=$(curl -sf -X POST "$url" -H "Content-Type: application/json" -d "$body" 2>/dev/null) || { echo "FAIL: $name"; ((FAIL++)); return; }
  else
    resp=$(curl -sf "$url" 2>/dev/null) || { echo "FAIL: $name"; ((FAIL++)); return; }
  fi
  echo "PASS: $name"
  ((PASS++))
}

echo "=== Module 5 Smoke Test ==="
echo ""

check "Health" "$BASE/health"
check "Overview" "$BASE/overview"
check "Metrics" "$BASE/metrics"

echo ""
echo "--- Lesson 23: DevEx Engineering ---"
check "DevEx Survey" "$BASE/devex/survey" POST '{"team":"all"}'
check "DevEx Onboard" "$BASE/devex/onboard" POST '{"name":"test-eng","team":"platform-team"}'
check "CI Build" "$BASE/devex/ci/build" POST '{"service":"order-api"}'
check "Templates" "$BASE/devex/templates"

echo ""
echo "--- Lesson 24: IDP Design ---"
check "Service Catalog" "$BASE/idp/catalog"
check "Service Detail" "$BASE/idp/catalog/order-api"
check "Provision Database" "$BASE/idp/provision" POST '{"type":"database","name":"test-db","team":"platform-team","size":"small"}'
check "Create Service" "$BASE/idp/create-service" POST '{"name":"test-svc","template":"web-api-go","team":"platform-team"}'
check "Portal Stats" "$BASE/idp/portal/stats"

echo ""
echo "--- Lesson 25: GitOps & Progressive Delivery ---"
check "GitOps Applications" "$BASE/gitops/applications"
check "GitOps Sync" "$BASE/gitops/sync/order-api" POST '{}'
check "GitOps Drift" "$BASE/gitops/drift" POST '{"service":"order-api","drift_type":"replica_count"}'
check "Canary Deploy" "$BASE/gitops/canary" POST '{"service":"order-api","version":"v2.0.0"}'
check "Canary Failure" "$BASE/gitops/canary" POST '{"service":"payment-api","version":"v3.0.0-bad","simulate_failure":true}'
check "Promote" "$BASE/gitops/promote" POST '{"service":"order-api","from":"staging","to":"production"}'

echo ""
echo "--- Lesson 26: Service Mesh ---"
check "Mesh Topology" "$BASE/mesh/topology"
check "mTLS Status" "$BASE/mesh/mtls"
check "Circuit Breaker (normal)" "$BASE/mesh/circuit-breaker" POST '{"service":"payment-api"}'
check "Circuit Breaker (failure)" "$BASE/mesh/circuit-breaker" POST '{"service":"payment-api","simulate_failure":true}'
check "Distributed Trace" "$BASE/mesh/trace" POST '{"type":"place_order"}'
check "API Gateway" "$BASE/mesh/gateway"

echo ""
echo "--- Lesson 27: IaC 2.0 ---"
check "IaC Modules" "$BASE/iac/modules"
check "IaC Plan" "$BASE/iac/plan" POST '{"module":"database-postgresql"}'
check "IaC Apply" "$BASE/iac/apply" POST '{"module":"database-postgresql"}'
check "Policy Check" "$BASE/iac/policy-check" POST '{"module":"database-postgresql"}'
check "Policy Violation" "$BASE/iac/policy-check" POST '{"module":"database-postgresql","simulate_violation":true}'
check "Drift Detect" "$BASE/iac/drift-detect" POST '{"module":"database-postgresql"}'
check "Drift Simulate" "$BASE/iac/drift-detect" POST '{"module":"database-postgresql","simulate_drift":true}'
check "Cost Estimate" "$BASE/iac/cost-estimate"

echo ""
echo "--- Summary ---"
check "ROI Summary" "$BASE/roi"

echo ""
echo "================================"
echo "PASSED: $PASS"
echo "FAILED: $FAIL"
echo "TOTAL:  $((PASS + FAIL))"
echo "================================"

if [ "$FAIL" -gt 0 ]; then
  exit 1
fi
