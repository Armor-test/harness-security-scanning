package pipeline

import future.keywords.in
import future.keywords.if

# Ensure all required security scan steps executed successfully.
# Prevents bypassing of security gates by skipping scan stages.

required_scans := {
    "trivy_scan_api",
    "trivy_scan_worker",
    "snyk_sca_scan",
    "owasp_dep_check",
}

deny[msg] if {
    some scan in required_scans
    not step_completed(scan)
    msg := sprintf("BLOCKED: Required security scan '%s' did not complete successfully. All scans must pass before push.", [scan])
}

step_completed(step_id) if {
    some stage in input.pipeline.stages
    some step in stage.spec.execution.steps
    step.identifier == step_id
    step.status == "Success"
}

# Also check parallel step groups
step_completed(step_id) if {
    some stage in input.pipeline.stages
    some parallel_group in stage.spec.execution.steps
    some step in parallel_group.parallel
    step.identifier == step_id
    step.status == "Success"
}
