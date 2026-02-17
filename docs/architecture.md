# Architecture: Harness CI Container Security & SCA

## Design Decisions

### 1. Shift-Left Scan Ordering

**Decision**: SCA scanning runs BEFORE image build; container scanning runs AFTER build but BEFORE push.

**Rationale**: Developers get the fastest possible feedback on vulnerable dependencies without waiting for Docker builds. Container scanning catches OS-level vulnerabilities that SCA cannot detect. Images only reach registries after passing all security gates.

**Trade-off**: Sequential stages add ~5-10 minutes to total pipeline time vs running scans in parallel with builds. The security benefit outweighs the time cost.

### 2. Multi-Scanner Strategy

**Decision**: Include both open-source (Trivy, OWASP Dependency-Check) and commercial (Snyk, Wiz) scanners, with Trivy as the always-on default.

**Rationale**:
- **Trivy**: Free, fast (~30s per image), comprehensive CVE database, generates SBOMs
- **Snyk**: Superior dependency tree analysis, license compliance, fix suggestions
- **OWASP Dependency-Check**: Free, broad language support, NVD integration
- **Wiz**: Deep cloud context, runtime correlation, compliance frameworks

**Recommendation**: Run Trivy + one SCA tool (Snyk or OWASP) by default. Enable Snyk Container and Wiz for production-grade scanning with license/compliance analysis.

### 3. Registry Strategy

**Decision**: Support four registries (Docker Hub, ECR, GAR, Harness AR) with parallel push.

**Rationale**: Multi-registry support enables:
- **Docker Hub**: Public/community image distribution
- **AWS ECR**: AWS-native workloads with IAM integration
- **Google Artifact Registry**: GCP-native workloads (replaces deprecated GCR)
- **Harness AR**: Zero-config registry for Harness-native workflows

**Harness AR Implementation**: Uses `DockerRegistry` connector type with `providerType: Other` pointing to `pkg.harness.io/v2/`. No dedicated step type needed.

### 4. Three-Tier Policy Enforcement

| Environment | Policy Set | Critical | High | Max Count | CVE Age | Scan Completion |
|---|---|---|---|---|---|---|
| Development | Advisory | Warning | Warning | Warning | - | - |
| Staging | Standard | Error | Warning | Warning | - | Error |
| Production | Strict | Error | Error | Error | Error | Error |

**Rationale**: Progressive enforcement prevents developer friction while ensuring production security. Dev teams see warnings early; strict gates only apply to production paths.

### 5. Pipeline Parameterization

**Decision**: All pipeline values (connectors, repos, thresholds) are pipeline variables with `<+input>`, bound by input sets per environment.

**Rationale**: A single pipeline definition serves all environments. Input sets provide environment-specific configuration without duplicating pipeline YAML.

### 6. Jinja2 Pipeline Templates for Onboarding

**Decision**: Use Jinja2 templates for dynamic pipeline generation during bulk onboarding.

**Rationale**: Each repo may need different scanners, services, and Dockerfiles. Jinja2 conditionals (`{% if scanners.trivy %}`) generate pipeline YAML with only the relevant scan steps per repo, avoiding bloated pipelines with disabled steps.

## Pipeline Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        CI Build & Scan                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────┐    ┌──────────────┐    ┌───────────────┐  │
│  │  Stage 1: SCA   │───→│ Stage 2:     │───→│ Stage 3:      │  │
│  │  (Source Code)   │    │ Build Images │    │ Container     │  │
│  │                 │    │              │    │ Scanning      │  │
│  │ • Snyk SCA     │    │ • API svc    │    │               │  │
│  │ • OWASP DepChk │    │ • Worker svc │    │ • Trivy       │  │
│  │                 │    │              │    │ • Snyk        │  │
│  └────────┬────────┘    └──────┬───────┘    │ • Wiz         │  │
│           │ PASS               │ PASS       └───────┬───────┘  │
│           ↓                    ↓                    │ PASS     │
│                                                     ↓          │
│                                          ┌──────────────────┐  │
│                                          │ Stage 4: Push    │  │
│                                          │ (All Registries) │  │
│                                          │                  │  │
│                                          │ • Docker Hub     │  │
│                                          │ • AWS ECR        │  │
│                                          │ • Google GAR     │  │
│                                          │ • Harness AR     │  │
│                                          └──────────────────┘  │
│                                                                 │
│  OPA Policies: Applied on Security Tests stages                │
│  ┌──────────┐  ┌───────────┐  ┌────────────┐                  │
│  │ Advisory │  │ Standard  │  │  Strict    │                  │
│  │  (Dev)   │  │ (Staging) │  │  (Prod)    │                  │
│  └──────────┘  └───────────┘  └────────────┘                  │
└─────────────────────────────────────────────────────────────────┘
```

## Full Release Pipeline (Additional Stages)

The `ci-full-release.yaml` pipeline extends the above with:

```
Stage 4: Security Approval Gate
  → Manual approval from security-team user group
  → 24-hour timeout
  → Reviewer cannot be the pipeline executor

Stage 5: Push to Production Registries
  → Same parallel push to all registries
  → Only after human approval
```
