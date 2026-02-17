# Troubleshooting Guide

## Common Issues

### 1. Trivy Scan Fails with "permission denied"

**Symptom**: AquaTrivy step fails with Docker socket permission errors.

**Cause**: Trivy needs `privileged: true` for DinD (Docker-in-Docker) access.

**Fix**:
- Ensure the step has `privileged: true` in the spec
- If using Kubernetes infrastructure, configure the step group with a DinD sidecar:
  ```yaml
  stepGroup:
    sharedPaths:
      - /var/run
    stepGroupInfra:
      type: KubernetesDirect
      spec:
        serviceAccountName: harness-delegate
  ```
- If using Harness Cloud infrastructure, this is handled automatically

### 2. Snyk Authentication Failed

**Symptom**: Snyk step fails with "Authentication failed" or 401 error.

**Fix**:
1. Verify `snyk_api_token` secret exists in Harness
2. Go to Snyk Settings > API Token and regenerate if needed
3. Ensure the token has the correct org scope
4. Check that the secret reference matches: `<+secrets.getValue("snyk_api_token")>`

### 3. OWASP Dependency-Check Timeout

**Symptom**: OWASP step exceeds timeout (default 15m).

**Cause**: First run downloads the full NVD database (~2GB), which is slow.

**Fix**:
- Increase timeout to 30m for first run: `timeout: 30m`
- Add CLI flags to reduce scope: `--disableAssembly --disableYarnAudit`
- Subsequent runs use cached NVD data and are much faster

### 4. ECR Push Fails with "no basic auth credentials"

**Symptom**: BuildAndPushECR step fails with authentication error.

**Fix**:
1. Verify AWS connector has valid IAM credentials
2. Ensure the IAM user/role has these ECR permissions:
   ```json
   {
     "Effect": "Allow",
     "Action": [
       "ecr:GetAuthorizationToken",
       "ecr:BatchCheckLayerAvailability",
       "ecr:PutImage",
       "ecr:InitiateLayerUpload",
       "ecr:UploadLayerPart",
       "ecr:CompleteLayerUpload",
       "ecr:CreateRepository"
     ],
     "Resource": "*"
   }
   ```
3. Verify the ECR repository exists (or IAM has `ecr:CreateRepository`)
4. Check that `ecr_region` and `ecr_account_id` are correct

### 5. GAR Push Fails with "PERMISSION_DENIED"

**Symptom**: BuildAndPushGAR step fails with GCP permission error.

**Fix**:
1. Ensure the GCP service account has the `Artifact Registry Writer` role
2. Verify Artifact Registry API is enabled in the GCP project
3. Check that the GAR repository exists: `gcloud artifacts repositories list --location=us`
4. Verify `gar_host`, `gar_project_id`, and `gar_image_name` are correct

### 6. Pipeline Stage Skipped Due to OPA Policy

**Symptom**: Push stage is skipped; logs show "BLOCKED" by OPA policy.

**Fix**:
- This is working as designed. Review the STO dashboard for vulnerability details
- To proceed in dev:
  - Use the dev input set (`fail_on_severity: critical`)
  - Or temporarily change the policy set to advisory mode
- To fix properly: address the vulnerabilities flagged in the scan results

### 7. Onboarding Script Rate Limited

**Symptom**: `scripts/onboard.py` fails with HTTP 429 errors.

**Fix**:
- The script has built-in exponential backoff, but for large batch onboarding:
  - Process repos in smaller batches (10-20 at a time)
  - Add a delay between repos in `repos.yaml`
  - Retry failed repos separately

### 8. Harness AR Push Fails

**Symptom**: Push to Harness Artifact Registry fails.

**Fix**:
1. Verify the Harness AR connector uses:
   - URL: `https://pkg.harness.io/v2/`
   - Provider Type: `Other`
2. Ensure the `harness_ar_username` and `harness_ar_token` secrets are correct
3. Verify your Harness plan includes Artifact Registry

### 9. SBOM Not Generated

**Symptom**: Trivy scan completes but no SBOM artifact appears.

**Fix**:
1. Ensure the Trivy step has `sbom.format: spdx-json` configured
2. Check that the STO module is enabled (SBOM storage requires STO)
3. Verify the image was successfully scanned (SBOM is generated alongside scan)

### 10. Wiz Scan Fails with "client authentication error"

**Symptom**: Wiz step fails with authentication error.

**Fix**:
1. Verify `wiz_client_id` and `wiz_client_secret` secrets are correct
2. Ensure the Wiz service account has the "Scanner" role
3. Check that the Wiz tenant URL is reachable from Harness Cloud
4. Wiz requires an enterprise license - verify your account status

## Getting Help

- Harness Support: https://support.harness.io
- Harness Community: https://community.harness.io
- Harness Documentation: https://developer.harness.io/docs
