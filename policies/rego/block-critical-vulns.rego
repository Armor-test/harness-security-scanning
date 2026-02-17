package securityTests

import future.keywords.in
import future.keywords.if

# Block any pipeline execution that has Critical severity vulnerabilities.
# Applied as an enforced policy in all environments.
deny[msg] if {
    some issue in input.securityTests.issues
    issue.severity == "Critical"
    msg := sprintf("BLOCKED: Critical vulnerability found - %s (CVE: %s) in %s", [
        issue.title,
        issue.refId,
        issue.target,
    ])
}
