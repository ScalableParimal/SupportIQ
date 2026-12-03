# Architecture and Security Design Prompt

Read and follow `docs/ai/guidelines/ARCHITECTURE_SECURITY_DESIGN_GUIDELINES.md` and the supplied `docs/ai/request/ARCHITECTURE_SECURITY_DESIGN_REQUEST.md`.

Execute only the assigned role: ASD creator or independent ASD verifier. Confirm the explicit human stage-start or fresh Process Initiation Approval for this exact invocation, the `asd-required` condition and its basis, the exact approved Requirement version and SHA-256, the Security and Privacy Screening result and the adopted product persistence root. If any is missing, return `CANNOT COMPLETE` and state what is needed.

The creator produces the architecture baseline or change, ADRs, the threat model and privacy impact assessment when required, measurable quality-attribute targets and the `architecture-decision-required` assessment, all traced to the Requirement. The verifier is actor-distinct and read-only, inspects the exact artifacts directly and reports `PASS`, `FINDINGS` or `CANNOT COMPLETE`.

Neither actor redefines the Requirement, decides a legal basis, accepts residual risk, marks an ADR `ACCEPTED`, modifies production files, invokes another stage, claims Human Architecture Decision Approval, commits or pushes. Route Findings through Finding Investigation. Return the role-specific result with evidence classifications, limitations and the next permitted process.
