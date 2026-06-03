#!/usr/bin/env bash
# OCPBUGS-66387 / KCS 7134611: remove pinned operand image and re-apply NFD CR.
# Does NOT delete NFD CSV. Requires cluster-admin oc access.
set -euo pipefail

NS=openshift-nfd
CR=nfd-instance
LOG=/home/ydandge/.cursor/debug-e0a197.log
RUN_ID="${RUN_ID:-post-fix}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

log_json() {
  local hyp="$1" msg="$2" data="$3"
  printf '%s\n' "{\"sessionId\":\"e0a197\",\"runId\":\"${RUN_ID}\",\"hypothesisId\":\"${hyp}\",\"location\":\"nfd-66387-apply-fix.sh\",\"message\":\"${msg}\",\"data\":${data},\"timestamp\":$(date +%s000)}" >>"$LOG"
}

echo "=== Baseline ==="
PINNED_BEFORE=$(oc get nodefeaturediscovery "$CR" -n "$NS" -o jsonpath='{.spec.operand.image}' 2>/dev/null || true)
log_json "H1" "operand image before fix" "{\"pinned\":\"${PINNED_BEFORE}\"}"
echo "spec.operand.image (before): ${PINNED_BEFORE:-<empty>}"

echo "=== Delete CR (operand workloads removed) ==="
oc delete nodefeaturediscovery "$CR" -n "$NS" --wait=true

echo "=== Apply CR without spec.operand.image ==="
oc apply -f "${SCRIPT_DIR}/nfd-instance-cr-4.19.yaml"

echo "=== Waiting for nfd-master (up to 5m) ==="
oc rollout status deployment/nfd-master -n "$NS" --timeout=300s || true

PINNED_AFTER=$(oc get nodefeaturediscovery "$CR" -n "$NS" -o jsonpath='{.spec.operand.image}' 2>/dev/null || true)
DEPLOY_IMG=$(oc get deploy nfd-master -n "$NS" -o jsonpath='{.spec.template.spec.containers[0].image}' 2>/dev/null || true)
READY=$(oc get pods -n "$NS" -l app=nfd-master -o jsonpath='{.items[0].status.containerStatuses[0].ready}' 2>/dev/null || echo "false")
RS_COUNT=$(oc get rs -n "$NS" -l app=nfd-master --no-headers 2>/dev/null | awk '$2+$3>0' | wc -l)
PROBE_ERR=$(oc describe pod -n "$NS" -l app=nfd-master 2>/dev/null | grep -c '8080.*connection refused' || true)

log_json "H1" "operand image after fix" "{\"pinned\":\"${PINNED_AFTER}\",\"deployImage\":\"${DEPLOY_IMG}\"}"
log_json "H3" "pod and rollout after fix" "{\"masterReady\":\"${READY}\",\"activeReplicaSets\":\"${RS_COUNT}\",\"probe8080Errors\":\"${PROBE_ERR}\"}"

echo ""
echo "=== Post-fix summary ==="
echo "spec.operand.image (after): ${PINNED_AFTER:-<empty>}"
echo "deployment image:         ${DEPLOY_IMG}"
echo "nfd-master ready:         ${READY}"
echo "active RS (desired>0):      ${RS_COUNT}"
echo "probe 8080 errors:        ${PROBE_ERR}"
oc get rs,pods -n "$NS" -l app=nfd-master -o wide 2>/dev/null || true

if [[ -z "${PINNED_AFTER}" ]] && [[ "${READY}" == "true" ]] && [[ "${PROBE_ERR}" -eq 0 ]]; then
  echo "PASS: fix verified"
  log_json "FIX" "verification pass" "{}"
  exit 0
fi
echo "FAIL or INCOMPLETE: review output above"
log_json "FIX" "verification incomplete" "{}"
exit 1
