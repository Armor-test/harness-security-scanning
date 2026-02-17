# Harness CI Container Security & SCA Scanning

Complete setup for Harness CI pipelines with integrated container security scanning and Software Composition Analysis (SCA). Includes sample applications with vulnerable dependencies, multi-scanner integration, OPA governance policies, multi-registry push, and a bulk repo onboarding script.

## What's Included

| Component | Description |
|---|---|
| **Sample App** | Node.js API + Python worker service with intentionally vulnerable dependencies |
| **3 Pipeline Variants** | Build+Scan, Scan-Only, Full Release (with approval gates) |
| **5 Scanner Integrations** | Trivy, Snyk SCA, Snyk Container, OWASP Dependency-Check, Wiz |
| **4 Registry Targets** | Docker Hub, AWS ECR, Google Artifact Registry, Harness AR |
| **5 OPA Policies** | Critical/High blocking, CVE age, max count, scan completion enforcement |
| **3 Policy Tiers** | Advisory (dev), Standard (staging), Strict (production) |
| **Onboarding Script** | Python-based bulk repo onboarding via Harness REST API |
| **Jinja2 Templates** | Dynamic pipeline generation per repo/scanner configuration |

## Quick Start

```bash
# 1. Clone the repo
git clone <this-repo-url>
cd harness-security-scanning

# 2. Set up secrets in Harness UI (see docs/setup-guide.md Step 1)

# 3. Import connectors from .harness/connectors/

# 4. Import the main pipeline
#    .harness/pipelines/ci-build-scan.yaml

# 5. Run with the dev input set
#    .harness/inputsets/dev-inputset.yaml

# 6. Bulk onboard repos
export HARNESS_ACCOUNT_ID="your-account-id"
export HARNESS_API_KEY="your-api-key"
./scripts/onboard.sh --dry-run   # validate first
./scripts/onboard.sh             # execute
```

## Pipeline Architecture

```
SCA Scan (source) → Build Images → Container Scan (images) → Push to Registries
     │                    │                  │                       │
  Snyk SCA            Docker             Trivy              Docker Hub
  OWASP DepChk       Build              Snyk Container     AWS ECR
                                         Wiz                Google GAR
                                                            Harness AR
```

## Project Structure

```
├── sample-app/              # Multi-service app with vulnerable deps
│   ├── api-service/         # Node.js Express API
│   └── worker-service/      # Python Celery worker
├── .harness/                # Harness pipeline configurations
│   ├── pipelines/           # 3 pipeline variants
│   ├── inputsets/           # Dev/Staging/Prod input sets
│   ├── templates/           # Reusable step & stage templates
│   └── connectors/          # Registry & scanner connectors
├── policies/                # OPA governance
│   ├── rego/                # 5 Rego policy files
│   └── policy-sets/         # 3 enforcement tiers
├── scripts/                 # Automation
│   ├── onboard.py           # Bulk onboarding orchestrator
│   ├── lib/                 # Harness API client libraries
│   └── config/              # Onboarding configuration
└── docs/                    # Documentation
    ├── setup-guide.md       # Step-by-step setup
    ├── architecture.md      # Design decisions
    ├── scanning-matrix.md   # Scanner comparison
    └── troubleshooting.md   # Common issues
```

## Documentation

- [Setup Guide](docs/setup-guide.md) - Step-by-step setup instructions
- [Architecture](docs/architecture.md) - Design decisions and trade-offs
- [Scanner Matrix](docs/scanning-matrix.md) - Scanner feature comparison
- [Troubleshooting](docs/troubleshooting.md) - Common issues and fixes

## Customization

### Enable/Disable Scanners

Edit `scripts/config/repos.yaml` per repo:

```yaml
scan_config:
  scanners:
    - trivy              # Always recommended (free)
    - snyk_sca           # Requires Snyk token
    - snyk_container     # Requires Snyk token
    - owasp_dependency_check  # Free, slower
    - wiz                # Requires Wiz license
```

### Adjust Severity Thresholds

Via input sets or pipeline variables:
- `critical` - Only block on Critical CVEs (dev)
- `high` - Block on High+ CVEs (staging/prod)
- `medium` - Block on Medium+ CVEs
- `none` - Never block (advisory only)

### Add New Repos

1. Add entry to `scripts/config/repos.yaml`
2. Run `./scripts/onboard.sh`

## Requirements

- Harness account with CI + STO modules
- Python 3.8+ (for onboarding script)
- `pip install requests pyyaml jinja2`
