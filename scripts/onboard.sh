#!/usr/bin/env bash
#
# Harness CI Pipeline Bulk Onboarding - Bash Wrapper
#
# Usage:
#   export HARNESS_ACCOUNT_ID="your-account-id"
#   export HARNESS_API_KEY="your-api-key"
#   ./onboard.sh [--dry-run]
#
# Optional env vars:
#   HARNESS_BASE_URL  - Harness API base URL (default: https://app.harness.io)
#   CONFIG_PATH       - Path to onboarding config (default: config/onboarding-config.yaml)
#   REPOS_PATH        - Path to repos list (default: config/repos.yaml)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Validate required environment variables
: "${HARNESS_ACCOUNT_ID:?Error: HARNESS_ACCOUNT_ID is not set}"
: "${HARNESS_API_KEY:?Error: HARNESS_API_KEY is not set}"

HARNESS_BASE_URL="${HARNESS_BASE_URL:-https://app.harness.io}"
CONFIG_PATH="${CONFIG_PATH:-${SCRIPT_DIR}/config/onboarding-config.yaml}"
REPOS_PATH="${REPOS_PATH:-${SCRIPT_DIR}/config/repos.yaml}"

# Check Python dependencies
echo "Checking Python dependencies..."
pip install -q requests pyyaml jinja2 2>/dev/null || {
    echo "Warning: Failed to install dependencies. Ensure requests, pyyaml, and jinja2 are available."
}

echo "Starting Harness onboarding..."
echo "  Account ID: ${HARNESS_ACCOUNT_ID}"
echo "  Base URL:   ${HARNESS_BASE_URL}"
echo "  Config:     ${CONFIG_PATH}"
echo "  Repos:      ${REPOS_PATH}"
echo ""

python3 "${SCRIPT_DIR}/onboard.py" \
    --config "${CONFIG_PATH}" \
    --repos "${REPOS_PATH}" \
    --account-id "${HARNESS_ACCOUNT_ID}" \
    --api-key "${HARNESS_API_KEY}" \
    --base-url "${HARNESS_BASE_URL}" \
    "$@"
