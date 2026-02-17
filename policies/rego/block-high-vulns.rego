package securityTests

import future.keywords.in
import future.keywords.if

# Block pipeline execution when High or Critical severity vulnerabilities are found.
# Applied in staging and production environments.
deny[msg] if {
    some issue in input.securityTests.issues
    issue.severity in {"Critical", "High"}
    msg := sprintf("BLOCKED: %s vulnerability - %s (CVE: %s) in %s", [
        issue.severity,
        issue.title,
        issue.refId,
        issue.target,
    ])
}
