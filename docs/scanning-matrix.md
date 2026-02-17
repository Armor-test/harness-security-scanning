# Scanner Comparison Matrix

## Container Security Scanners

| Feature | Aqua Trivy | Snyk Container | Wiz |
|---|---|---|---|
| **Cost** | Free / OSS | Free tier + paid plans | Enterprise only |
| **Scan Speed** | ~30s per image | ~60s per image | ~90s per image |
| **CVE Database** | NVD, GitHub Advisory, vendor feeds | Snyk Intel Vuln DB | Wiz Vuln DB |
| **OS Package Scanning** | Yes | Yes | Yes |
| **Language Package Scanning** | Yes | Yes | Yes |
| **SBOM Generation** | SPDX, CycloneDX | SPDX | CycloneDX |
| **License Detection** | Basic | Comprehensive | Comprehensive |
| **Fix Recommendations** | Upgrade suggestions | Detailed fix PRs | Remediation guidance |
| **Harness STO Integration** | Native (AquaTrivy step) | Native (Snyk step) | Native (Wiz step) |
| **Secret Detection** | Yes | No | Yes |
| **Misconfiguration** | Dockerfile, K8s, Terraform | No | Yes (IaC) |
| **Runtime Correlation** | No | No | Yes (cloud context) |
| **Compliance Frameworks** | No | SOC2, HIPAA, PCI | SOC2, HIPAA, PCI, CIS |
| **API/CLI** | Both | Both | Both |

## SCA (Software Composition Analysis) Scanners

| Feature | Snyk Open Source | OWASP Dependency-Check |
|---|---|---|
| **Cost** | Free tier (200 tests/mo) + paid | Free / OSS |
| **Scan Speed** | ~30-60s | ~2-5 minutes |
| **Languages** | 10+ (Node, Python, Java, Go, etc.) | 10+ (Java, .NET, Node, Python, etc.) |
| **Vulnerability DB** | Snyk Intel Vuln DB (proprietary) | NVD (NIST) |
| **Transitive Dependencies** | Full dependency tree | Direct dependencies primarily |
| **License Compliance** | Yes | Limited |
| **Fix PRs** | Auto-generated | No |
| **Reachability Analysis** | Yes (paid) | No |
| **Harness STO Integration** | Native (Snyk step) | Native (OWASP step) |
| **False Positive Rate** | Low | Medium |
| **Offline Support** | No (cloud API) | Yes (local NVD mirror) |

## Recommended Scanner Combinations

### Minimal (Free, Fast)
- **Container**: Trivy
- **SCA**: OWASP Dependency-Check
- **Best for**: Open-source projects, small teams, budget-conscious

### Standard (Balanced)
- **Container**: Trivy + Snyk Container
- **SCA**: Snyk Open Source
- **Best for**: Most teams, good coverage with fix suggestions

### Enterprise (Comprehensive)
- **Container**: Trivy + Snyk Container + Wiz
- **SCA**: Snyk Open Source + OWASP Dependency-Check
- **Best for**: Regulated industries, compliance requirements, large orgs
