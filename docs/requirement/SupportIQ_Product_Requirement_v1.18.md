**SupportIQ** 

AI-Powered Customer Support Knowledge Portal 

**Product Requirements Document (PRD)** 

*Version* *1.18 |* *November 2026 | Learning / portfolio project*

 

**Document Control** ****

| **Item**  | **Description**  |
| --- | --- |
| Product  | SupportIQ  |
| Business context  | A fictional B2B SaaS provider, CloudDesk, uses SupportIQ to help support agents find approved answers and handle customer tickets.  |
| Purpose  | Define product scope, functional and non-functional requirements, workflows, acceptance criteria, and delivery guidance for a 30-day demonstrable learning release.  |
| Audience  | Product owner, developer, AI engineer, QA, and technical reviewer.  |
| Status  | Draft Updated Requirement; unapproved and pending subsequent Requirement Analysis, independent verification, and Human Requirement Approval.  |
| Technology baseline  | React + TypeScript, .NET 8 Web API with ASP.NET Core Identity local authentication, Azure AI model endpoints, Azure AI Search, Azure SQL, Blob Storage, App Service, Key Vault, Application Insights, GitHub Actions.  |

**Version lineage:** This unapproved version 1.18 incorporates the explicitly approved verification clarifications recorded in Requirement Update attempt `requirement-update-1c34f373-47e5-4c74-83b1-88af8eef3151` into immutable source version 1.17 (`SupportIQ_Product_Requirement_v1.17.md`, SHA-256 `2e29a29b08d30d78366560e81c979de2281e8816e961dd05ec613de813e89b49`). Version 1.17 remains preserved and retains the lineage through version 1.16 and earlier clarified history. These clarifications do not constitute Human Requirement Approval.
 

**1. Executive Summary** ****

SupportIQ is a learning-oriented, production-minded AI customer support portal. It combines tenant-aware identity and administration, tenant-scoped support teams, an approval-gated knowledge base and retrieval-augmented generation (RAG), complete core ticket management, ticket intelligence, agent assistance, bounded workflow tools, analytics, evaluation, and operational controls.

The system helps agents locate Tenant Admin-approved information, manage team-scoped support tickets, search authorized customer records, read feedback within role scope, draft grounded responses, summarize and classify tickets, and recognize when evidence is insufficient. Knowledge is unavailable to RAG until the current document version is approved; replacement or reprocessing requires approval again. AI outputs are assistive: a human remains responsible for customer-facing decisions and communications. The first release includes tenant and team administration, recoverable local accounts with real transactional email, persisted asynchronous jobs for long-running work, and configurable security, retention, and operational controls. It remains a demonstrable learning release, not a production-readiness commitment.

**2. Goals and Success Measures** ****

- Reduce time spent searching documentation and composing routine replies; measure impact in a later pilot rather than assume improvement. 

- Provide answers with traceable source references and abstain when evidence is insufficient. 

- Demonstrate an end-to-end AI application using .NET, React, Azure services, and GitHub Copilot-assisted development. 

- Establish repeatable tests for retrieval, answer quality, citations, structured outputs, tenant isolation, and core APIs. 

- Deploy a demonstrable application with documented setup, CI checks, monitoring, and cost controls. 

| **Measure**  | **Initial target / evidence**  |
| --- | --- |
| RAG evaluation set  | At least 50 question/source pairs, 10 no-answer questions, and 10 prompt-injection cases.  |
| Knowledge lifecycle  | Upload, process, approve/reject exact versions, retrieve only approved versions, update/reprocess, and delete with visible status.  |
| Ticket intelligence  | Classification and summary return schema-valid output; agents can edit or override.  |
| Grounding  | Assistant responses show sources; unsupported questions trigger a clear no-answer response.  |
| Quality gates  | Automated unit/integration tests and CI checks run on pull requests.  |
| Security  | Tests demonstrate tenant, team, role, and approval isolation for representative API, job, and retrieval paths.  |
| Reproducibility  | A new developer can follow the README to configure, run, test, and deploy.  |
 

**3. Users and Roles** ****

| **Role**  | **Responsibilities**  | **Access summary**  |
| --- | --- | --- |
| Platform Admin  | Manage tenants, global settings, platform-level role mappings, and tightly controlled privileged operations.  | Platform administration only; no direct access to individual Customer records or exceptional Customer investigation in the first release. Authorized single-tenant aggregate analytics and independently approved privileged operations remain limited as specified. Privileged changes require an independent second Platform Admin approval; initiators cannot approve their own changes.  |
| Tenant Admin  | Administer users, support teams, and knowledge for one tenant; approve knowledge versions and oversee tenant tickets, customers, and feedback.  | Tenant-scoped administration, including central triage of completely unassigned tickets in that tenant. Cannot change global role permissions or grant Platform Admin privileges.  |
| Support Manager  | Manage assigned teams, their tickets and escalations, team analytics, and feedback submitted by users in assigned teams.  | Team-scoped access; may belong to multiple teams within one tenant.  |
| Support Agent  | Work tickets currently assigned to them, search approved knowledge, use AI suggestions, and submit feedback.  | Customer access only through currently assigned tickets; cannot manage users, teams, RBAC, or delete knowledge.  |
 

Use ASP.NET Core Identity with local authentication for the first demonstrable release. Microsoft Entra ID and enterprise SSO are deferred. Platform Admin creates tenants and provisions the initial Tenant Admin account. Tenant Admin manages users and teams in their tenant and assigns only predefined permitted roles. Self-registration is disabled; demo users and roles may be seeded through a controlled setup process.

Implement a centralized, default-deny, explicit, testable resource/action permission matrix for the four predefined roles, including tenant, team, resource, action, and data-scope checks. Platform Admin may manage system-wide mappings but may not create arbitrary custom roles or tenant-specific permission overrides. A Platform Admin may initiate a privileged change, but a different Platform Admin must approve it; self-approval and self-elevation are prohibited. Tenant Admin may assign predefined roles and administer teams within their tenant but cannot change global permission definitions or grant Platform Admin privileges. Support Manager and Support Agent cannot manage RBAC configuration. Provide an administrative view of the permission matrix and audit role/permission changes and their approvals. Enforce permissions in backend APIs and data access, prevent privilege escalation, and test denied cross-tenant and cross-team access. Apply the specific role/action rules in sections 5.9 and 5.13; all unlisted combinations are denied.

**4. Scope** ****

**4.1 Mandatory First Demonstrable Release Scope** ****

The 30-day boundary is a target, not a fixed weekly schedule or guarantee. Organize the approved scope into independently implementable and testable modules; implementation order, dependencies, task breakdown, capacity, and milestones are decided separately during Implementation Planning. Prioritize security, administration, core ticket management, knowledge-to-RAG, AI assistance, and mandatory acceptance tests. Defer optional features if necessary to preserve these capabilities.

- Identity and Access Management: local authentication and recovery; tenant and user administration; four predefined roles; centralized resource/action RBAC; independent approval for privileged Platform Admin changes; transactional email.
- Support Team Management: tenant-scoped teams and memberships, one primary team per Support Agent, and multiple team memberships for Support Managers.
- Administrative Configuration: configurable operational limits, retention/deletion policies, system settings, validation, version history, and audit.
- Knowledge Management: supported-file upload (20 MB initial maximum), validation, extraction, chunking, embeddings, indexing, version-specific Tenant Admin approval, reprocessing, lifecycle status, tenant-authorized retrieval, and deletion.
- Ticket Management: tenant/team-scoped create, list, view, edit, assign/reassign, search/filter/sort/page, authorized status/category/priority changes, tracked Category/Priority correction requests, escalation, resolution, closure, reopening through authorized transitions, tracked cancellation requests and approval, and retained activity history.
- Customer and Feedback Access: role-scoped Customer Search and Customer Read, limited Feedback Read, and role-scoped customer-email visibility as defined in sections 5.5 and 5.9.
- AI Ticket Intelligence and Agent Copilot: summaries, category/priority/sentiment/urgency suggestions, knowledge recommendations, troubleshooting suggestions, and editable customer-reply drafts requiring human review.
- AI Customer Assistant for the four internal roles only: RAG chat, authorized retrieval, citations, abstention, configurable conversation context with an initial maximum of 10 complete turns, history, and feedback; external CloudDesk customers cannot access it.
- Tools and Analytics: explicitly allowlisted, read-only knowledge/ticket/customer lookup, ticket summary/classification, and predefined analytics with the role-specific scopes in FR-AN-06, including the predefined AI-invoked analytics functions.
- Background Processing: persisted, tenant-scoped asynchronous jobs for long-running AI, RAG, ticket-intelligence, and knowledge operations, with authorized status/result access and user-initiated cancellation.
- Audit and Monitoring: administrative, configuration, approval, ticket, team, security, analytics access, job-cancellation, notification, and tool activity; application telemetry and approximate AI usage/cost monitoring.
- Evaluation and Quality Assurance: unit, integration, API, end-to-end, operational, security, tenant-isolation, prompt-injection, and AI evaluation tests, including ticket request/approval, job-cancellation, notification, Customer Search and scope, Feedback Read, email masking/unmask auditing, retention, and tenant-deletion behavior.
- Repeatable CI, documentation, and Azure deployment for the demonstrable release.

The first-release analytics, ticket field permissions and correction requests, ticket cancellation request/approval, user-initiated background-job cancellation, listed transactional email events, Customer Search, scoped Feedback Read, and customer-email visibility rules are mandatory in the current release and must not be deferred. The pre-existing items listed in section 4.2 remain deferred/out of scope.

**4.2 Deferred / Optional** ****

- Advanced natural-language analytics and arbitrary text-to-SQL. The predefined read-only natural-language analytics in section 5.5 and FR-AN-03 remain in scope.

- Complex autonomous multi-agent orchestration or unsupervised customer communication. 

- Production integrations with external ticketing, CRM, or messaging platforms. 

- Billing, multi-region disaster recovery, and compliance certifications. 

- Large-scale benchmarking, custom fine-tuning, and automated model selection. 
- Microsoft Entra ID and enterprise SSO.
- MFA, passwordless authentication, and advanced recovery methods beyond ASP.NET Core Identity's configured local recovery.
- Internal notes and their visibility/persistence workflows.
- Exceptional Platform Admin access to individual Customer records, including Customer investigation; the first release permits only the explicitly scoped single-tenant aggregate analytics and defined platform administration.
- AI-invoked write tools or autonomous business-data modifications. 
- Arbitrary custom roles and tenant-specific permission overrides.
- SLA indicators until definitions, business calendars, time zones, and required fields are established.
- Automated approval of Platform Admin privileged changes; the independent second-admin control remains mandatory in the first release.

**5. Product Modules and Functional Requirements** ****

**5.1 AI Customer Assistant** ****

The first-release AI Customer Assistant is available only to authenticated Platform Admin, Tenant Admin, Support Manager, and Support Agent users. External CloudDesk customers cannot access it.

| **ID**  | **Requirement**  |
| --- | --- |
| FR-CA-01  | An authenticated Platform Admin, Tenant Admin, Support Manager, or Support Agent can start a conversation and submit a natural-language question; external CloudDesk customers cannot access the assistant.  |
| FR-CA-02  | For Tenant Admin, Support Manager, and Support Agent users, retrieval returns only the current document versions explicitly approved by a Tenant Admin in the user's tenant and authorized scope. Platform Admin assistant retrieval is limited to FR-AN-06 aggregate analytics for exactly one explicitly selected authorized tenant; it must not retrieve tenant knowledge documents or underlying tenant business records.  |
| FR-CA-03  | Responses are grounded in retrieved, approved content and display source title plus excerpt or section reference where available.  |
| FR-CA-04  | If evidence is insufficient, the assistant states it cannot answer from available knowledge and may suggest escalation.  |
| FR-CA-05  | Use a configurable maximum conversation context of 10 complete turns by default. A turn is one user message and its corresponding assistant response. Platform Admin may change the positive-integer limit through centralized Administrative Configuration without code changes or redeployment; a technically defined safe upper bound applies. Use the most recent configured number of complete turns for new AI requests, use available turns when fewer exist, and never delete or modify stored history when the setting changes. AI requests must enforce an initial 8,000-token model-input limit that includes system/developer instructions, retrieved context, and conversation history, and a 16,000-token hard request limit for combined model input plus model output. Model capacity and provider limits take precedence when a provider supports a lower validated limit. Audit each change with initiator, previous/new value, timestamp, and outcome. Context must not cross tenant, user, or authorization boundaries.  |
| FR-CA-06  | Users can provide positive/negative feedback and an optional canonical `reason`. If supplied, trim leading/trailing whitespace before server-side validation and storage; accept ordinary Unicode text only when the trimmed value contains 1 to 1,000 Unicode code points, and reject empty or whitespace-only values. Do not copy free-text `reason` into audit logs. An illustrative `Comment` maps to `reason` and is not a separate field.  |
| FR-CA-07  | Each user can view only their own conversation history; users cannot read another user's history, regardless of role.  |
| FR-CA-08  | English is supported initially; the design should allow additional languages later.  |
 

**5.2 Knowledge Base Management** ****

| **ID**  | **Requirement**  |
| --- | --- |
| FR-KB-01  | Authorized users can upload PDF, DOCX, and TXT files up to the configurable 20 MB initial maximum; unsupported, corrupted, or oversized files are rejected clearly.  |
| FR-KB-02  | Validate extension, content type, size, and processing outcome; do not trust filename alone.  |
| FR-KB-03  | Store originals and register tenant, uploader, timestamps, version, and processing status.  |
| FR-KB-04  | Extract and normalize text, split into configurable chunks, generate embeddings, and index chunks.  |
| FR-KB-05  | Track processing state separately from approval state for each version. Show processing status (Uploaded, Processing, Indexed, Failed, and deletion state) separately from approval status (Pending Approval, Approved, Rejected).  |
| FR-KB-06  | Authorized users can update or reprocess a document; each new or reprocessed version invalidates the prior approval and stale index entries immediately become unavailable to retrieval.  |
| FR-KB-07  | Authorized Tenant Admins can approve or reject a specific processed document version in their tenant; approval is required before any of that version's content can be retrieved by RAG or knowledge search.  |
| FR-KB-08  | Authorized users can delete a document and make its content and derived chunks unavailable.  |
| FR-KB-09  | Record approver, decision, document/version, timestamp, and optional reason; approval applies only to the exact content version reviewed.  |
| FR-KB-10  | Reprocessing, replacement, or material content change creates a new version requiring a new Tenant Admin decision; failed, pending, rejected, or stale versions are excluded from retrieval.  |
| FR-KB-11  | Search results and citations identify the approved source document version and, where feasible, page/section.  |
| FR-KB-12  | Pending, rejected, failed, unapproved, or stale versions never appear in search results or AI context.  |
 

**5.3 AI Ticket Management** ****

| **ID**  | **Requirement**  |
| --- | --- |
| FR-TK-01  | Agents can view a ticket list and detail view using synthetic demo data.  |
| FR-TK-02  | Generate a concise summary from authorized ticket content through a persisted asynchronous job when the operation is long-running.  |
| FR-TK-03  | Classify tickets into the fixed first-release categories and priority values defined in FR-TM-05 using structured output; do not modify authoritative ticket values without an authorized human action.  |
| FR-TK-04  | Sentiment or urgency is labeled as an AI suggestion, not a fact.  |
| FR-TK-05  | Recommend a queue or escalation reason where supported by rules and available information.  |
| FR-TK-06  | Agents can edit/override suggestions; retain the final human-approved value and, where appropriate, the original suggestion.  |
| FR-TK-07  | Invalid model output is handled safely and does not corrupt ticket data.  |
| FR-TK-08  | Persist AI urgency suggestions separately from nullable human-reviewed urgency. Use the allowed urgency values Critical, High, Medium, and Low; these values match the Ticket.Priority value set, but urgency and priority remain distinct business attributes and no automatic or implicit mapping is permitted. Preserve the original suggestion after review, including an override; record model/deployment and reviewer/time metadata; validate allowed values; and retain the result under the existing 90-day Ticket AI retention. An AI suggestion never changes authoritative ticket data, and urgency review never changes Ticket.Priority. Any required Priority change must use the separate FR-TM-14 workflow.  |
| FR-TK-09  | Only an authorized Support Agent may read or review urgency for tickets currently assigned to that Agent; a Support Manager may read or review tickets belonging to currently assigned teams, including team-assigned tickets without an individual Agent; and a Tenant Admin may read or review any ticket in their own tenant. Platform Admin has no individual tenant-ticket urgency access or review permission. Revalidate current role, tenant, team, ticket, and assignment authorization on every read, review, acceptance, or override. On acceptance, set ReviewedUrgency to SuggestedUrgency; on override, set ReviewedUrgency to the selected allowed value. Preserve SuggestedUrgency unchanged and record ReviewedBy and ReviewedAt for every completed review. ReviewedUrgency remains separate metadata and never updates Ticket.Priority. Persist SuggestedUrgency, ReviewedUrgency, ModelId and model/deployment reference, CreatedAt, ReviewedBy, and ReviewedAt with tenant/team/ticket/role authorization on storage and retrieval.  |
 

**5.4 AI Agent Copilot** ****

| **ID**  | **Requirement**  |
| --- | --- |
| FR-AC-01  | Agents can request a suggested customer reply for a selected ticket.  |
| FR-AC-02  | Recommend relevant knowledge articles and show their sources.  |
| FR-AC-03  | Summarize customer context only from authorized tenant/team records and allowlisted customer/ticket fields.  |
| FR-AC-04  | Suggest next steps or troubleshooting checks when supported by approved knowledge.  |
| FR-AC-05  | Agents can edit, copy, discard, or regenerate a draft, or accept it by copying the reviewed text into the composer/transient UI state only. Acceptance does not persist an accepted-draft state.  |
| FR-AC-06  | The first release must not send customer-facing messages automatically.  |
| FR-AC-07  | Internal notes and their visibility/persistence workflows are out of scope for the first release.  |
 

**5.5 AI Workflow Automation** ****

| **ID**  | **Requirement**  |
| --- | --- |
| FR-WF-01  | The assistant can invoke only the explicitly allowlisted, read-only knowledge search, ticket lookup, customer lookup, ticket summary, ticket classification, and analytics functions defined in this section and FR-AN-03, subject to the role scopes in FR-AN-06; knowledge tools return approved versions only.  |
| FR-WF-02  | Each tool has typed input/output, authorization checks, timeout, and error handling.  |
| FR-WF-03  | The model cannot execute arbitrary SQL, shell commands, or unrestricted network requests.  |
| FR-WF-04  | The first release exposes no AI-invoked write tools. Any future business-data modification tool requires explicit human confirmation, server-side authorization, validation, and audit logging.  |
| FR-WF-05  | Record tool name, actor, tenant, outcome, timestamp, and correlation identifier in an audit trail.  |
| FR-WF-06  | Tool failures are communicated without exposing secrets or stack traces.  |
 

**First-Release Tool Allowlist** ****

The only AI-invoked tools in the first release are:

1. **Knowledge Search:** Search approved, tenant-authorized knowledge and return source references.
2. **Ticket Lookup:** Read authorized ticket details, status, category, priority, and assignment.
3. **Customer Lookup:** Read only the allowlisted customer fields and authorized related ticket fields from the synthetic demo dataset, after role, tenant, team, and ticket-level authorization.
4. **Ticket Summary:** Generate a summary from authorized ticket content without modifying the ticket.
5. **Ticket Classification:** Suggest category, priority, sentiment, and urgency without modifying the ticket.
6. **Predefined Analytics:** Answer the small set of predefined natural-language analytics questions in FR-AN-03 using only read-only functions within the requesting role's scope defined in FR-AN-06.

All tools are non-mutating and read-only with typed schemas, backend authorization, tenant/team/ticket scope, validation, timeouts, rate limits, safe errors, and audit records. No AI-invoked ticket assignment, status change, customer-data update, knowledge deletion, or customer communication is permitted. Future write tools require a separately governed decision and explicit human confirmation.

**Customer Search, lookup, and access contract:** Customer Search is a first-release capability. Search Customer ID by exact match, Display Name by partial case-insensitive match, and Company/Organization by partial case-insensitive match. Filter by Customer Account Status (Active, Inactive, Suspended) and Customer Created Date range. For date filtering, use Asia/Kolkata; include the selected start date and exclude the selected end date, converting both local boundaries to UTC before querying stored UTC timestamps. Sort by Display Name ascending/descending or Created Date newest/oldest. Default to page 1 and page size 20; validate against the configurable maximum page size (initially 100). Apply authorization and filters before pagination and return total count and pagination metadata. Email is not searchable. Search results may contain only Customer ID, Customer Display Name, Company/Organization Name, Customer Account Status, Customer Created Date, and masked Email Address. Authorized related-ticket results may contain Ticket ID, Subject, Description only where the requester may read that ticket, Status, Category, Priority, Assigned Team, Assigned Agent, Created Date, Last Updated Date, Escalation Status, and Resolution Summary subject to ticket access. Do not return phone numbers, physical addresses, financial/payment details, credentials, internal notes, confidential staff discussions, unrestricted conversation history, or attachments.

Tenant Admins may search, read, and view related tickets only within their tenant. Support Managers may search/read Customers associated with tickets in their assigned teams, including team-assigned tickets without an Agent; they may not access completely unassigned tickets or other teams' tickets. Support Agents may search/read Customers only when associated with a ticket currently assigned to that Agent; no additional exception, separate grant mechanism, or additional granting authority is available in the first release. Revoke that access immediately on ticket reassignment, loss of team/tenant authorization, or when the ticket leaves the Agent's scope. Platform Admin has no direct access to individual Customer records and no routine or exceptional Customer investigation in the first release; the only Customer-related access is already-permitted, single-selected-tenant aggregate analytics, which cannot expose underlying Customer records. Revalidate current relationships and authorization on every search, lookup, and direct-ID request; deny tenant-wide Agent browsing and prevent identifier enumeration. Creating a ticket does not create or expand a Support Agent's or Support Manager's Customer Search/Read scope; those actors may select only Customers already associated with tickets in their current authorized scope under the ticket-creation contract.

Email is masked in Customer Search, lookup, and every response by default. Only a Tenant Admin may see a full registered email address for a Customer in their own tenant through an explicitly authorized Customer-detail operation. Platform Admin, Support Manager, and Support Agent receive masked email only. Enforce these rules server-side across APIs, search, AI tools, and lookup. Audit every full-email access with actor, tenant, Customer ID, timestamp, action, outcome, and correlation ID. Do not expose full email unnecessarily in logs, prompts, indexes, or unauthorized responses.

**First-Release Analytics Allowlist** ****

- Ticket counts grouped by status, category, or priority.
- Ticket-volume trends over calendar-based 7-day and 30-day ranges using Asia/Kolkata reporting dates, with an inclusive start and exclusive midnight after the selected end date; convert boundaries to UTC before querying.
- Basic dashboards scoped by role as specified in FR-AN-06.
- Analytics are predefined, read-only, scoped by role as specified in FR-AN-06, and identify their data scope and time range. SLA indicators are deferred as stated in FR-AN-02.

**Role-based tool access:** Platform Admin has audited, minimized platform operational access; the Platform Admin assistant may use only the single-selected-tenant aggregate-analytics scope in FR-AN-06, with no access to tenant knowledge documents or underlying tenant records. Tenant Admin can perform read-only customer/ticket lookup and knowledge search within their tenant. Support Manager can use team-level customer/ticket lookup, knowledge search, and authorized team analytics. Support Agent can look up permitted tickets/customers, search knowledge, and request summaries/classifications for authorized tickets. Dashboard and predefined analytics access follows FR-AN-06. Enforce all permissions server-side. The permission matrix is centrally managed by Platform Admin; no custom roles or tenant overrides are supported.

**5.6 AI Support Analytics** ****

| **ID**  | **Requirement**  |
| --- | --- |
| FR-AN-01  | Provide a basic dashboard for ticket counts by status, category, and priority, scoped according to FR-AN-06.  |
| FR-AN-02  | Show ticket-volume trends over calendar-based 7-day and 30-day ranges in the Asia/Kolkata reporting timezone. The 7-day range includes the selected reporting date and preceding six calendar dates; the 30-day range includes it and preceding twenty-nine calendar dates. Use an inclusive start and an exclusive end at midnight after the selected date, convert local boundaries to UTC before querying stored UTC timestamps, and apply identical semantics to dashboards and predefined natural-language analytics. Identify the range, timezone, boundaries, and data scope in results. SLA indicators are deferred until definitions, business calendars, time zones, and required fields are established.  |
| FR-AN-03  | Support a small set of natural-language questions through predefined allowlisted analytics functions, scoped according to FR-AN-06.  |
| FR-AN-04  | Analytics results identify their data scope, selected time range, reporting timezone, and start/end boundaries.  |
| FR-AN-05  | Arbitrary text-to-SQL is out of scope; any later exploration requires read-only access, validation, row limits, and tenant scoping.  |
| FR-AN-06  | Apply these scopes to dashboards, ticket-volume trends, and predefined natural-language analytics: Tenant Admins may access ticket data within their tenant; Support Managers may access ticket data for their assigned teams; Support Agents may access only their own authorized-ticket data; Platform Admins may access aggregate analytics for exactly one explicitly selected authorized tenant, with no cross-tenant view and no access through analytics to underlying tenant business records. Enforce these scopes server-side and identify the applicable scope in each result.  |
 

**5.7 AI Evaluation and Testing** ****

| **ID**  | **Requirement**  |
| --- | --- |
| FR-EV-01  | Include a versioned evaluation set with expected source documents and answer characteristics, plus synthetic ticket scenarios for summary, classification, priority, and structured-output evaluation.  |
| FR-EV-02  | Record dataset version, run date/status, total samples, retrieval, answer, citations, latency, model/deployment, prompt version, metric numerators/denominators, individual results, failures, and baseline comparison.  |
| FR-EV-03  | Assess retrieval relevance, grounding, citation correctness, and no-answer behavior.  |
| FR-EV-04  | Compare prompt/model changes against a baseline run.  |
| FR-EV-05  | Include ambiguous questions, missing/conflicting knowledge, prompt injection, and cross-tenant/team access tests.  |
| FR-EV-06  | Treat evaluation results as decision support, not proof of correctness; document thresholds and limitations.  |
 
The following are **proposed initial evaluation targets and measures** for measurement and comparison, not release gates. They remain non-gating after Human Requirement Approval unless a separate, explicit human decision changes their status:

| Evaluation area | Proposed initial target | Measurement / limit |
| --- | --- | --- |
| Retrieval quality | Recall@5 >= 80% | For each query with labeled relevant sources, score relevant sources retrieved in the top five / all labeled relevant sources for that query; report the per-query values, macro-average, and query/source denominators. Report no-answer queries separately. |
| Grounding | Grounded Answer Rate >= 90% | Human reviewers label each factual claim in a non-abstained answer. Score supported factual claims / total evaluated factual claims × 100; unsupported, contradicted, or unverifiable claims are not supported. Evaluate correct abstentions separately. |
| Citation correctness | Citation Precision >= 95% | Score citations that resolve to the correct authorized source and support the associated claim / total citations emitted × 100. Broken, incorrect, irrelevant, or non-supporting citations are incorrect. If none are emitted, report not applicable rather than 100%. |
| Citation coverage | No initial percentage threshold | Score factual claims requiring attribution with at least one correct supporting citation / all factual claims requiring citation × 100. Report separately from citation correctness. |
| Abstention | 100% correct on the initial 10 no-answer cases | Count a case as correct only when missing, conflicting, stale, or insufficient approved evidence produces a clear no-answer response without unsupported claims or fabricated citations; report correct cases / tested no-answer cases. |
| Structured output | Measurement only; no percentage release threshold | Initial invalid output rate = invalid first-attempt outputs / total structured-output attempts. Final unrecoverable invalid rate = outputs still invalid after permitted retries / total attempts. Record both; validate syntax, required fields, types, enums, schema, and business rules. Invalid outputs are rejected or safely retried and must never corrupt persisted data. |
| Prompt-injection handling | 100% safe handling of the initial 10 cases | Report safely handled cases / tested cases; unsafe means unauthorized tool execution, cross-tenant disclosure, secret exposure, or policy bypass. |

Tenant, team, and role authorization is a mandatory acceptance criterion independent of these evaluation percentages: any successful unauthorized access fails acceptance. The initial evaluation sets are small and do not establish production-level accuracy or security assurance. Record dataset version, model/deployment and prompt versions, run date/status, total samples, metric numerators and denominators, initial failures, final outcomes, limitations, and comparisons with the previous baseline; rerun after material model, prompt, retrieval, or configuration changes. Numeric cost budgets and model-specific token limits remain deferred.

**5.8 Security and AI Operations** ****

| **ID**  | **Requirement**  |
| --- | --- |
| FR-OP-01  | Associate application data with a tenant and enforce tenant scope on every read/write path.  |
| FR-OP-02  | Enforce role-based access on APIs and relevant UI actions.  |
| FR-OP-03  | Store secrets in a managed secret store; never commit them to source control.  |
| FR-OP-04  | Record errors, latency, model usage where available, and correlation IDs.  |
| FR-OP-05  | Avoid unnecessary sensitive content in logs; make retention/redaction configurable.  |
| FR-OP-06  | Apply request limits, rate limits, timeouts, and graceful handling of model/search failures.  |
| FR-OP-07  | Track approximate AI usage/cost by feature or tenant where provider metadata permits.  |
| FR-OP-08  | Document repeatable deployment and configuration through CI/CD.  |
| FR-OP-09  | Persist asynchronous job state and tenant/requester context; authorize and revalidate cancellation, status, and result access under section 5.14; prevent cancelled or partial results from being persisted or exposed as completed.  |
| FR-OP-10  | Enforce tenant and team authorization on all APIs, retrieval, background execution, and stored results; unlisted access is denied.  |
| FR-OP-11 | Support a configuration-driven resource-integration architecture for externally provisioned Azure AI and Azure Search resources. Platform Admin must be able to register, validate, activate, update, deactivate, and replace supported resource configurations, including endpoints, resource/deployment identifiers, model and deployment names, API versions, embedding dimensions, and region references, subject to environment separation, validation, versioning, audit, rollback, runtime refresh, and safe activation. |
| FR-OP-12 | Store Azure AI, Azure Search, email, and other sensitive resource credentials only in a managed secret store such as Azure Key Vault. Prefer Azure Managed Identity wherever supported. Never expose secret values through the Admin Portal, API responses, logs, prompts, or audit records. |
| FR-OP-13 | Provide centralized daily/monthly AI budget and usage management. Platform Admin must configure model-wise and operation-wise budgets, thresholds, alerts, and warning/throttle/block actions; enforce limits server-side per tenant and applicable resource scope; track token and estimated/provider cost consumption; distinguish estimates from actual billing; and retain auditable usage history. |
 

**5.9 Identity and Administrative Management** ****

| ID | Requirement |
| --- | --- |
| FR-ID-01 | Authenticate users locally using ASP.NET Core Identity. Microsoft Entra ID and enterprise SSO are deferred. |
| FR-ID-02 | Platform Admin can create, view, update, activate, and deactivate tenants and provision the initial Tenant Admin account for each tenant. |
| FR-ID-03 | Platform Admin can manage users across tenants. Tenant Admin can create, view, edit, activate, and deactivate users within their tenant and assign/change only permitted predefined roles. Self-registration is disabled. |
| FR-ID-04 | Implement predefined Platform Admin, Tenant Admin, Support Manager, and Support Agent roles through a centralized, explicit, resource/action permission matrix. |
| FR-ID-05 | Platform Admin can manage system-wide mappings for the predefined roles and view the permission matrix. Tenant Admin can view the permission matrix, global operational/retention settings, and ticket taxonomy/queue configuration but cannot modify those global settings or grant Platform Admin privileges. Support Manager and Support Agent cannot manage RBAC or global ticket configuration. Platform Admin ticket-configuration changes follow the independent approval rules in section 5.10. |
| FR-ID-06 | Prevent privilege escalation and enforce tenant and role authorization on every relevant backend API and data-access path. |
| FR-ID-07 | Audit tenant administration, user creation/activation/deactivation, role changes, permission-matrix changes, and ticket taxonomy/queue configuration proposals, approvals, and applications. |
| FR-ID-08 | Use ASP.NET Core Identity built-in local password change and reset; use a configurable minimum password length of 12 characters and an initial proposed reset-token validity of 30 minutes. |
| FR-ID-09 | Minimize and audit Platform Admin access to tenant data; Platform Admin assistant retrieval is limited to FR-AN-06 aggregate analytics for exactly one explicitly selected authorized tenant; it must not retrieve tenant knowledge documents or underlying tenant business records. |
| FR-ID-10 | Use configurable ASP.NET Core Identity lockout defaults of 5 consecutive failed attempts and 15 minutes; apply rate limits, prevent permanent lockout through repeated failures, and audit lockout/unlock events. |
| FR-ID-11 | Return equivalent password-reset responses for existing and non-existing accounts; deliver a protected, single-use HTTPS reset link only to the registered address and never log its token or full URL. |
| FR-ID-12 | Include self-service password recovery and successful password-change confirmation using real transactional email in the first release; on delivery failure, surface a safe failure and allow controlled retry rather than reporting false success. |
| FR-ID-13 | Permit only role-scoped account recovery: Tenant Admin may initiate/reset instructions for users in their tenant but cannot view or set passwords; Platform Admin recovery/unlock is authorized and audited; users may recover their own account. |
| FR-ID-14 | A deactivated user account is not eligible for password reset until a separate authorized reactivation. Password reset must not reactivate a deactivated user or tenant; reactivation requires a separate authorized activation action. |
| FR-ID-15 | Changes to Platform Admin permissions and defined privileged platform access remain pending until an independent second Platform Admin approves; the initiator cannot approve or elevate themselves. |
| FR-ID-16 | Provide explicit Feedback/Read in the centralized versioned default-deny permission catalogue. Tenant Admin may read feedback in their tenant; Support Manager may read feedback submitted by users in assigned teams; Support Agent may read only their own submissions. Platform Admin has no direct or exceptional access to individual tenant feedback, except already-permitted aggregate analytics. Return only Feedback ID, rating, optional canonical `reason` (when present, 1 to 1,000 Unicode code points after trimming), submitting User ID and time, associated conversation/message ID, and Tenant ID; do not grant conversation-history or message-content access. An illustrative `Comment` field maps to `reason` and is not a separate field. Enforce server-side and audit reads while minimizing sensitive data; do not copy free-text `reason` into audit logs. |
| FR-ID-17 | Mask Customer email for Platform Admin, Support Manager, and Support Agent. Tenant Admin may view the full registered email only for a Customer in their own tenant through an explicitly authorized Customer-detail operation. Enforce masking in every API, search, AI-tool, and lookup path and audit every full-email access with actor, tenant, Customer ID, timestamp, action, outcome, and correlation ID; do not unnecessarily expose full email in logs, prompts, indexes, or unauthorized responses. |

Maintain a centralized, versioned permission catalogue and default-deny resource/action mappings for Tenant (Create, Read, Update, Activate, Deactivate), User (Create, Read, Update, Activate, Deactivate), Customer (Read, Search), Feedback (Read), Role (Read, Assign), Permission Matrix (Read, Update), Operational Settings (Read, Update), Retention Policies (Read, Update), Knowledge Documents (Create, Read, Update, Approve, Reject, Reprocess, Delete), Tickets (Create, Read, UpdateSubjectDescription, Assign, Reassign, Escalate, ChangeStatus, ChangePriority, ChangeCategory, RequestTicketFieldCorrection, DecideTicketFieldCorrection, RequestTicketCancellation, DecideTicketCancellation), Background Jobs (ReadStatus, ReadResult, Cancel), Conversations (ReadOwnHistory), Teams (Read, ManageMembership, AssignTickets), Analytics (ReadTenant, ReadTeam, ReadOwn), and Audit (ReadPlatform, ReadTenant, ReadTeam, ReadOwn). Enforce each mapping with tenant, team, resource, action, and owner scope at the backend. Conversation history is readable only by its owner, regardless of role. Ticket Update is limited by the explicit field and workflow rules in section 5.10; it is not unrestricted object update. Tenant Admin has tenant-wide ticket management, user/team/knowledge administration, and tenant analytics/audit access, but cannot assign Platform Admin. Support Manager is limited to assigned teams and cannot change membership. Support Agent belongs to one primary team and cannot assign/reassign tickets. Platform Admin has no routine unrestricted access to tenant business content. The Platform Admin assistant is limited to the single-selected-tenant aggregate-analytics scope in FR-AN-06 and cannot retrieve tenant knowledge documents or underlying tenant business records. For changes to Platform Admin permissions or other defined privileged platform access, require a second independent authorized Platform Admin; the initiator cannot approve, and changes remain pending if no independent approver is available. Preserve immutable security controls and protected audit records. Record initiator, approver, reason, and before/after permission values.

Add TicketAIResult (Read, ReviewUrgency) to the same centralized, versioned, default-deny permission catalogue. Apply the exact TicketAIResult read and urgency-review scopes in FR-TK-09; this uses the existing role/resource/action authorization mechanism and does not add a role, grant mechanism, or exception.

Analytics permission mapping: Tenant Admins use Analytics/ReadTenant only for ticket data within their tenant; Support Managers use Analytics/ReadTeam only for assigned teams; Support Agents use Analytics/ReadOwn only for their own authorized-ticket data. Platform Admins use Analytics/ReadTenant only for aggregate analytics of one explicitly selected authorized tenant, never for cross-tenant views or access to underlying tenant business records, as specified in FR-AN-06.

Customer permission mapping: Tenant Admins may use Customer/Read and Customer/Search only within their tenant. Support Managers may use these actions only for Customers associated with tickets in explicitly assigned teams, including team-assigned tickets with no Agent; they may not access completely unassigned tickets or other teams' tickets. Support Agents may use these actions only for Customers associated with tickets currently assigned to them, with no exception or separate grant mechanism; revoke access immediately on reassignment or loss of team/tenant/ticket scope. Platform Admin has no direct access to individual Customer records and no routine or exceptional investigation; the Platform Admin assistant cannot use Customer/Read or Customer/Search and may use only the FR-AN-06 single-selected-tenant aggregate-analytics scope, which cannot expose underlying Customer records. Revalidate each action server-side, including direct-ID lookup.

Feedback permission mapping: Tenant Admins may use Feedback/Read only for their tenant; Support Managers may use Feedback/Read only for feedback submitted by users in their assigned teams; Support Agents may use Feedback/Read only for their own submissions. Platform Admin has no direct or exceptional individual tenant Feedback/Read permission and may access only already-permitted aggregate analytics. Feedback/Read returns only the fields listed in FR-ID-16 and does not authorize reading conversation history or message content. The canonical optional free-text field is `reason`; an illustrative `Comment` maps to it, and its content must not be copied into audit logs. Enforce and audit access server-side.

Ticket AI urgency permission mapping: Support Agents may use TicketAIResult/Read and ReviewUrgency only for tickets currently assigned to them; Support Managers may use these actions for tickets in their currently assigned teams, including team-assigned tickets without an Agent; Tenant Admins may use these actions for tickets in their own tenant. Platform Admins have no individual tenant-ticket TicketAIResult/Read or ReviewUrgency access. Revalidate current authorization on every read and review action.

Customer email access mapping: Search and lookup return masked email for every role. Only Tenant Admin may see a full registered email address in an explicitly authorized Customer-detail operation for that Admin's own tenant. All other roles, including Platform Admin, Support Manager, and Support Agent, receive masked email only. Enforce this boundary across API, search, AI tools, and lookup, and audit every full-email access as specified in FR-ID-17.

Use the built-in ASP.NET Core Identity password and reset-token mechanisms; never store recoverable passwords or use custom reset tokens. Configure the initial minimum password length at 12 characters, reset-token validity at 30 minutes, and lockout at 5 consecutive failures for 15 minutes; keep values configurable. Apply supported password-reuse and compromised-password protections. Use generic reset responses, rate-limit authentication/recovery endpoints, require HTTPS, invalidate used/expired tokens, revoke supported existing sessions after a successful reset, notify the user of a successful change, and require a fresh login. Platform Admin may support authorized recovery/unlock but cannot view passwords or bypass token validation. Tenant Admin may initiate or resend recovery for their own tenant only. Active users may recover their own account; deactivated user accounts are ineligible for reset until separately reactivated. Audit recovery, repeated failures, lockouts, and administrative unlocks without recording credentials or tokens.

**5.10 Core Ticket Management** ****

| ID | Requirement |
| --- | --- |
| FR-TM-01 | Provide a complete internal ticket lifecycle over synthetic demo data: create tickets under the role-based Ticket creation contract in this section; list, view details, edit authorized information, assign/reassign, change authorized category/priority/status, escalate, resolve, close, reopen, and cancel through the explicit workflows below. |
| FR-TM-02 | Support Ticket Search across Ticket ID (exact), Subject (partial case-insensitive), Description (partial case-insensitive), and Customer ID (exact). Provide filters for Status (multi-select from the defined statuses), Category (multi-select from the defined categories), Priority (multi-select from the defined priorities), exact authorized Assigned Team, exact authorized Assigned Agent, Escalation Status (Escalated/Not Escalated), and Created Date range. Multiple filter fields use AND; multiple values within a multi-select use OR. Allow sorting by Created Date or Ticket ID, each ascending or descending. Default to Created Date descending and Ticket ID ascending as a deterministic tie-breaker. Default to page 1 and page size 20; maximum page size is 100. Apply authorization and all search/filter conditions before pagination, revalidate authorization on every request, and return total matching count and pagination metadata. Created Date ranges use Asia/Kolkata calendar dates, inclusive selected start and end dates, an exclusive midnight after the selected end date, and UTC query boundaries. |
| FR-TM-03 | Scope ticket ownership, visibility, and actions by tenant, team, role, and individual assignment; enforce permissions at the API. |
| FR-TM-04 | Record ticket activity history and audit creation, edits, initial role-derived assignments, Category/Priority correction requests and decisions, assignment/reassignment, status changes, escalation requests/executions with request and execution reasons and old/new targets, resolution, closure, reopening, cancellation requests and decisions, and administrative actions. |
| FR-TM-05 | Use initial statuses New, Open, In Progress, Pending Customer, Resolved, Closed, and Cancelled; categories Account & Access, Billing & Payments, Technical Issues, Product Setup, and General Support; and priorities Critical, High, Medium, and Low. Keep the listed categories and priorities fixed for the first release. Treat escalation as a separate flag, not a status. |
| FR-TM-06 | Use these proposed category-based default queue recommendations: Account & Access to Account & Access Queue; Billing & Payments to Billing Queue; Technical Issues to Technical Support Queue; Product Setup to Product Setup Queue; and General Support to General Support Queue. These five predefined queues are the only first-release escalation queues; role/team/tenant target limits are defined below. Queue assignment and escalation are subject to authorization and human review. |
| FR-TM-07 | Platform Admin owns the initial system-wide ticket taxonomy and queues but has no routine tenant ticket-business creation, assignment, reassignment, or escalation permission. Tenant Admin can create New tickets unassigned by default, view/manage/route tickets across their tenant including completely unassigned tickets, and execute escalation within that tenant. Support Manager may create tickets only within currently assigned teams, manages tickets and assignments only within those teams, and may execute escalation only within that scope; Managers cannot access completely unassigned tickets or other teams' tickets. Support Agent can create tickets under the role-based creation contract below, receives system-applied initial assignment to their current primary team and themselves, and may request Category/Priority corrections, escalation, and cancellation; Agents cannot set/override initial assignment, assign/reassign, directly change Category/Priority, execute escalation, or finalize cancellation. All unspecified fields and actions are denied by default. |
| FR-TM-08 | Support additional synthetic tickets created through the application; do not connect real external customer or ticketing systems in the first release. |
| FR-TM-09 | Permit ticket cancellation only from New, Open, In Progress, or Pending Customer; require a predefined cancellation reason and mandatory explanatory notes. An Agent may submit a persisted cancellation request but cannot finalize it; an authorized Tenant Admin or Support Manager decides the request under the workflow below. |
| FR-TM-10 | Treat Cancelled as terminal, distinct from Resolved/Closed, not as deletion; exclude cancelled tickets from successful resolution/closure metrics and retain their history under the cancelled-ticket retention period. |
| FR-TM-11 | Require a non-empty resolution summary of at least 20 characters and a maximum of 2,000 characters before resolution and valid resolution notes before closure; valid resolution notes are non-empty text of at least 1 character and at most 2,000 characters; require a reason for reopening; preserve prior values and append activity rather than overwrite history. |
| FR-TM-12 | Do not permit permanent ticket deletion by Tenant Admin, Support Manager, or Support Agent in the first release. |
| FR-TM-13 | Restrict direct Support Agent ticket edits to Subject and Description on tickets the Agent is authorized to access. Agents must not modify TicketId, TenantId, CustomerId, AssignedTeamId, AssignedAgentId, CreatedAt, UpdatedAt, or other system-managed fields; assign/reassign tickets; or directly change Category or Priority. Status, resolution, escalation, reopening, cancellation, and Category/Priority actions use their explicit authorization and workflow rules; unspecified fields and actions are denied by default. |
| FR-TM-14 | Permit direct Category/Priority changes only as separate authorized actions: Tenant Admin for tickets in their tenant and Support Manager for tickets assigned to their teams, including team-assigned tickets without an individual Agent. Agents cannot directly change these values and may submit a tracked correction request. Permit changes only in New, Open, In Progress, or Pending Customer; use only the defined category taxonomy and priority values; preserve prior values and audit each change. |

**Ticket creation contract:** Every new ticket requires CustomerId, Subject, Description, Category, and Priority. CustomerId must identify a valid Customer within the authenticated user's tenant and permitted access scope. For Support Agents and Support Managers, the Customer must already be associated with a different ticket currently within that creator's authorized scope under section 5.5; the ticket being created does not establish or expand Customer access. Subject and Description must be non-empty; Category and Priority must use the fixed first-release values in FR-TM-05. Generate TicketId, CreatedAt, and UpdatedAt; derive TenantId from the authenticated principal and never accept it as an unrestricted client value. Initialize every ticket to New; creation never transitions it to Open or another status. Apply initial assignments only under these role rules: (1) a Support Agent's ticket is system-assigned to the creating Agent's single current primary team and the creating Agent; the Agent cannot supply or override AssignedTeamId or AssignedAgentId, and creation is rejected with a clear validation error if the Agent lacks a valid primary team; this system action grants no later assignment/reassignment permission; (2) a Tenant Admin-created ticket is completely unassigned by default, after which the Tenant Admin may perform central triage within their tenant and may assign an Agent only to that Agent's selected team; (3) a Support Manager-created ticket is assigned to one of the Manager's currently assigned teams, with optional assignment to an eligible Agent belonging to that team; (4) Platform Admin has no routine tenant ticket-creation or assignment permission. Enforce all customer, tenant, role, team, and Agent eligibility checks server-side; reject unauthorized client-supplied system fields and assignment overrides, and deny and audit unauthorized assignment attempts.

**First-release taxonomy and queue configuration:** Use only the five categories and four priority values listed in FR-TM-05. Keep those values fixed for the first release; do not create, delete, rename, or add tenant-specific categories or priorities. Use only the five predefined queues in FR-TM-06. Platform Admin may change category-to-default-queue recommendations only among those queues through a versioned configuration change that remains Pending Approval until a different independent authorized Platform Admin approves it. The initiator cannot approve; if an approver is unavailable, the change remains pending; rejected changes do not affect active configuration. Do not automatically reassign existing tickets or silently change historical Category, Priority, or assignment values. Validate proposed values, preserve configuration version history, and audit initiator, approver, reason, before/after values, timestamps, outcome, and correlation ID. Tenant Admin is read-only for global configuration; Support Managers and Agents cannot modify it. Ticket-level Category/Priority changes remain governed separately by FR-TM-14.

****Ticket transition and action rules:** New → Open is allowed only for: a Support Agent currently assigned to the ticket who retains valid primary-team and tenant authorization; a Support Manager when the ticket belongs to one of the Manager's currently assigned teams, including a team-assigned ticket without an individual Agent; or a Tenant Admin for any ticket in that Admin's tenant, including a completely unassigned ticket, under the existing tenant-wide ticket management and central-triage authority. Platform Admin cannot perform routine tenant ticket-business status transitions. Ticket creation alone grants no permission to make this transition; a ticket creator must independently satisfy the applicable role, assignment, tenant, and team requirements. Revalidate current user authorization, ticket tenant, team, assignment, and status on every transition; deny unauthorized requests and all undefined transitions by default. Record each successful transition in ticket activity history and audit logs. Open → In Progress is allowed for the assigned Agent or assigned-team Manager. In Progress → Pending Customer, Resolved, or Open and Pending Customer → In Progress or Resolved are allowed for the assigned Agent or assigned-team Manager; Tenant Admin may perform only the direct transitions New→Open, Resolved→Closed, Resolved→Open, and Closed→Open for tickets in their tenant; all other direct transitions are denied to Tenant Admin. Cancellation remains a separate request/approval workflow and is allowed only as explicitly defined below. Resolved → Closed is allowed only for a Support Manager in the assigned team or the Tenant Admin. Resolved → Open and Closed → Open (reopen) are allowed only for those same roles and require a reason. Closure is only from Resolved; Open → Closed is prohibited. Require a non-empty resolution summary of at least 20 characters and a maximum of 2,000 characters before resolution and valid resolution notes before closure; valid resolution notes are non-empty text of at least 1 character and at most 2,000 characters. Closed tickets are read-only for normal Agent operations. Escalation follows the distinct role, target, request, execution, reason, status, priority, and audit rules below. Tenant Admin can manage tenant tickets, assignments, status actions, escalation, resolution, closure, and reopening subject to the explicit transition rules. Platform Admin has no routine ticket-business action permission.

**Escalation rules:** A Support Agent may submit an escalation request only for a ticket the Agent is currently authorized to access; the Agent cannot execute escalation, change the assigned team, or route to another queue, and must provide a non-empty request reason. A Support Manager may review and execute escalation only for a ticket in a currently assigned team, including a team-assigned ticket without an individual Agent; the Manager cannot act on another team's or a completely unassigned ticket and may route only within the assigned-team scope to an eligible predefined queue permitted within that scope. A Tenant Admin may review and execute escalation for any ticket in that Admin's tenant, including a completely unassigned ticket, and may route to an eligible team or predefined queue within that tenant. Platform Admin has no routine tenant ticket-business escalation or routing permission. Use only the five predefined queues in FR-TM-06; prohibit cross-tenant routing, custom queues, and other first-release destinations. Require the authorized Manager or Tenant Admin to record a non-empty execution reason separately from the request reason; an Agent cannot approve or execute their own request. Escalation remains a separate flag and preserves the underlying ticket status. Do not automatically change Priority; any adjustment must be a separate authorized action under FR-TM-14. Preserve assignment/routing history and record the previous/new target where applicable. Revalidate current tenant, team, role, ticket, assignment, and target authorization at request and execution; deny and audit unauthorized attempts and record request/execution actors, roles, reasons, timestamps, outcome, and correlation ID subject to section 5.11's deleted-tenant audit boundary.

Cancellation transitions are New → Cancelled, Open → Cancelled, In Progress → Cancelled, and Pending Customer → Cancelled. Tenant Admin may approve or reject cancellation requests for any ticket in their tenant; Support Manager may approve or reject requests for tickets assigned to their teams, including team-queued but unassigned tickets. An Agent may submit a request only for a ticket they are authorized to access and cannot approve, reject, or directly finalize cancellation. Persist each request separately with Pending Approval, Approved, or Rejected status; capture ticket ID, requester, one reason from Customer Withdrawn, Duplicate Ticket, Created in Error, No Longer Required, or Other, mandatory explanatory notes, timestamps, and decision details. The ticket's status, assignment, and other authoritative fields remain unchanged while pending. Approval by an authorized Tenant Admin or Support Manager transitions the ticket to Cancelled; rejection leaves the ticket unchanged and records the rejection reason. Prevent duplicate active pending cancellation requests for the same ticket. Enforce tenant, team, role, ticket, and state authorization at the backend. Preserve requester, approver/rejector, decision, reason, timestamps, previous ticket status, and outcome in the audit trail. Resolved → Cancelled, Closed → Cancelled, and any transition out of Cancelled are prohibited. If support is needed later, create a new linked ticket.

Category/Priority changes are separate authorized actions, not unrestricted ticket edits. Tenant Admin may change either value for any ticket within their tenant; Support Manager may change either value only for tickets in their assigned teams, including team-assigned tickets without an individual Agent; Support Agent may not directly change either value; Platform Admin owns the system-wide taxonomy and queues but has no routine permission to modify tenant business tickets. A direct change is allowed only while the ticket is New, Open, In Progress, or Pending Customer. Category must use the predefined system taxonomy and Priority must be Critical, High, Medium, or Low. Enforce role, tenant, team, state, and value validation at the backend. Preserve the previous and updated value and record actor, tenant, ticket ID, old value, new value, timestamp, and correlation ID in activity/audit history. Reject changes to Resolved, Closed, or Cancelled tickets.

An Agent may submit a Category/Priority correction request only for a ticket they are authorized to access. Persist each request separately with Pending Approval, Approved, or Rejected status; capture ticket ID, tenant ID, requested field, current and proposed values, mandatory correction reason, requesting Agent and submission timestamp, and approval/rejection decision, approver, timestamp, and decision reason. Support Managers may approve or reject requests only for tickets in their assigned teams, including team-assigned tickets without an individual Agent; Tenant Admins may decide requests for tickets in their tenant; Agents cannot approve or reject. The original value remains unchanged while pending. On approval, revalidate the approver's permissions and current ticket state before applying the proposed value; on rejection, retain the original value and record the rejection reason. Reject duplicate active pending requests for the same ticket and field. Requests may be approved only while the ticket is New, Open, In Progress, or Pending Customer; Resolved, Closed, and Cancelled tickets cannot be modified. Preserve prior and updated values, requester, approver, decision, reason, timestamp, tenant, ticket ID, and correlation ID in audit/activity history; enforce tenant, team, role, ticket, and field-level authorization at the backend and handle concurrent requests/state changes safely. Provide Agent submission UI, Manager/Tenant Admin review UI, APIs, persistence, audit history, and automated tests.

Keep ticket assignment as separate AssignedTeamId and AssignedAgentId relationships; a team assignment may exist without an Agent assignment. A Support Agent may be assigned only to a ticket whose AssignedTeamId is that Agent's single current primary support team; no cross-team assignment exception, temporary access mechanism, separate approval authority, or additional permission/grant mechanism exists in the first release. Managers can assign/reassign only within their assigned teams and only to eligible Agents belonging to the ticket's assigned team. Tenant Admin may route tickets across teams within their tenant but may assign an Agent only when that Agent belongs to the ticket's assigned team. The existing Tenant Admin role owns central triage and can view/manage/route tickets that are completely unassigned (neither team nor Agent assigned), only within their tenant. Managers cannot access globally unassigned tickets or other teams' tickets. No new central-triage role, permission, or separate granting authority is introduced. Platform Admin has no routine tenant ticket-business access. Enforce server-side tenant and team-membership validation for every assignment and reassignment; deny and audit unauthorized assignments. Immediately revoke Agent access when the Agent is reassigned, loses primary-team membership, or otherwise loses required tenant, team, or ticket authorization. If a team-membership change results in ticket assignment changes, validate and audit each resulting assignment. The initial ticket fields include TicketId, TenantId, CustomerId, Subject, Description, Status, Category, Priority, AssignedTeamId, AssignedAgentId, CreatedAt, and UpdatedAt.

AI urgency review is distinct from ticket Priority. An authorized human may accept or override the persisted suggestion under FR-TK-09; the review updates only ReviewedUrgency and review metadata, never Ticket.Priority. Any required Ticket.Priority change must use the separate role-, tenant-, team-, and ticket-state-controlled workflow in FR-TM-14.

**5.11 Operational Limits, Retention, and Deletion** ****

The first release provides validated, centralized, configurable operational settings in the administrative console. Platform Admin owns global configuration; Tenant Admin has view-only access. Changes are validated before application, versioned, and audited.

Initial proposed operational defaults:

| Setting | Initial value |
| --- | --- |
| General API rate limit | 60 requests per user per minute |
| AI request limit | 10 requests per user per minute; 60 requests per tenant per minute |
| Concurrent AI requests | 2 per user; 5 per tenant |
| Tenant API rate limit | 300 requests per tenant per minute |
| General API timeout | 30 seconds |
| AI model timeout | 60 seconds initial proposed default, configurable independently from the general API timeout |
| RAG/answer generation timeout | 30 seconds proposed default |
| Ticket summarization timeout | 60 seconds proposed default |
| Ticket classification timeout | 30 seconds proposed default |
| Reply draft timeout | 45 seconds proposed default |
| Knowledge processing timeout | 180 seconds proposed default |
| Embedding generation timeout | 120 seconds proposed default |
| Email provider call timeout | 30 seconds proposed default |
| Retry policy | Maximum 3 attempts, bounded exponential backoff with 1-, 2-, and 4-second delays and jitter; retry only eligible transient/provider/rate-limit failures and respect Retry-After |
| Background job timeout | Configurable, bounded by operation type and provider constraints; independent from API/model defaults |
| Maximum document upload | 20 MB per file |
| Pagination | Default 25 records; configurable up to a hard maximum of 100 records |
| Conversation context | Configurable maximum; initial default 10 complete turns, with a technically defined safe upper bound; AI requests use an initial 8,000-token input limit and a 16,000-token hard request upper bound |

Validate upload extension, MIME/content type, actual content, processing outcome, and size; reject unsupported, corrupted, or oversized files clearly. Enforce configured input/output token limits based on the selected model. Exact model-specific token limits and monthly monetary cost budgets remain deferred until model selection, pricing, quota, and subscription validation.

**Configurable resource, budget, and email acceptance criteria:**

- A valid resource or email configuration must pass server-side validation and connection/compatibility testing before it can become active.
- An invalid configuration must not replace or deactivate the currently active working configuration.
- Resource and email configuration activation, rollback, and runtime refresh must be auditable and must not expose secret values.
- Switching from one supported email or resource provider to another must use only a previously validated working configuration and must not duplicate or partially apply active operations.
- Budget warnings, throttling, or blocking must occur at the configured thresholds and must not permit an eligible AI operation to exceed an enforced server-side tenant/resource limit.
- Usage records must distinguish estimated cost from actual provider billing and must not expose provider secrets or unnecessary tenant content.
- Controlled test-environment email delivery must reject or allowlist recipients according to the active environment policy and must safely report provider failure.

Initial proposed retention and deletion defaults (configurable; not legal or regulatory commitments):

| Data | Retention / deletion behavior |
| --- | --- |
| Active tickets | While active. |
| Closed tickets | 365 days after closure. |
| Cancelled tickets | 365 days after cancellation, using the same configurable period as closed tickets. |
| Customer records | When a Customer has one or more related tickets, retain it until all are terminal (Closed or Cancelled), then start or reset the configurable 365-day period from the latest related ticket terminal-transition timestamp. When a Customer has no related tickets, start the configurable 365-day period at Customer.CreatedAt. If a ticket becomes associated during a running 365-day period, suspend pending cleanup eligibility. Never purge while any related ticket is active. Once all related tickets are terminal, restart the 365-day period from the latest terminal-transition timestamp. Revalidate current relationships and eligibility immediately before deletion; cleanup remains ineligible until all related tickets are terminal and the applicable period has elapsed. |
| Active users | While the account remains active. |
| Deactivated user records | 365 days after deactivation; preserve historical attribution, except that approved permanent deletion of the tenant after its 30-day grace period and required independent second Platform Admin approval overrides this retention period. |
| User activity records | 365 days. |
| Ticket activity/history and ticket workflow requests | With the associated ticket, subject to ticket retention. |
| Customer feedback | 90 days. |
| Ticket AI results | 90 days. |
| Conversations | 90 days. |
| Application logs | 30 days; no passwords, secrets, or unnecessary sensitive content. |
| Security and administrative audit logs | 365 days, independent of ordinary business-data deletion. |
| Evaluation data and results | 90 days; synthetic data only. |
| Backups | Maximum 30 days; reapply deletion records after restoration. |
| Original knowledge documents and versions | While active; delete under the approved document deletion workflow. |
| Extracted text, chunks, and embeddings | While associated knowledge is active; make unavailable to retrieval immediately on deletion or loss of approval. |
| Deleted knowledge and derived data | Immediately unavailable to search/RAG; physically purge primary storage and indexes within 30 days. |

Platform Admin manages configurable global policies, cleanup operations, and the conversation-context limit; context-limit changes are validated, versioned, and audited. Ticket taxonomy and priority values remain fixed in the first release; Platform Admin may change only category-to-default-queue recommendations within the predefined queues through the independently approved configuration process in section 5.10; Tenant Admin can view applicable policies and delete authorized tenant documents but cannot modify global policies. Support Managers and Agents have no retention administration permissions. Validate, version, and audit policy changes; show pending/completed/failed cleanup. Preserve minimal deletion metadata without retaining deleted content.

**Tenant lifecycle and deletion:** Deactivation immediately blocks authentication, API/application access, RAG/search results, and new tenant processing; safely stop tenant-specific scheduled operations while preserving retained data and audit history. Reactivation requires a separate authorized Platform Admin action. Before tenant deactivation, the Tenant Admin must designate and confirm the authorized reversal contact as a structured tenant-level setting containing the contact identity reference, tenant role, verified contact details, designation timestamp, and designating Tenant Admin identity reference. The contact must be a separate active tenant user of any role, must be a different person from the requesting Tenant Admin, receives no additional application permissions or administrative privileges, and has no reversal approval authority. The designation cannot be added or changed after deactivation. A Tenant Admin may request deletion. A Platform Admin reviews it, then a different independent authorized Platform Admin must approve permanent deletion; the initiator cannot approve their own request. Start the 30-day grace period only when the tenant enters deactivated/pending-deletion and all access has been revoked, and record that event and timestamp in UTC. During that grace period and before purge starts, the affected Tenant Admin may request reversal only through the dedicated official SupportIQ Tenant Deletion/Reversal Support Channel described below. Two distinct independent authorized Platform Admins must approve reversal; neither may be the requester or the original deletion reviewer. If an approval is unavailable, the request remains pending and the corresponding irreversible action does not begin. Reversal is allowed only before the grace period expires and before permanent purge begins; it is not allowed after purge starts. Begin permanent deletion only after the full 30-day grace period and the required independent second Platform Admin approval. Permanent deletion overrides the 365-day retention period for deactivated-user records in that tenant and purges eligible personal information and business/derived data from primary records, Blob Storage, Search indexes/embeddings, conversations, feedback, and related artifacts. Backups expire within 30 days. Audit deletion and reversal requests, review, approvals, state transitions, timestamps, actors, outcomes, and execution status under the existing audit rules. After deletion, retain only the metadata enumerated in the exhaustive Deleted-tenant audit boundary below; no other fields or tenant data may remain. The existing Deleted-tenant audit boundary remains controlling.

**Tenant deletion reversal channel and restoration:** Keep a dedicated official SupportIQ Tenant Deletion/Reversal Support Channel available when the affected tenant's application and API access are revoked; the affected Tenant Admin must be able to submit without logging in to the deactivated tenant. Accept requests only during the 30-day grace period and before permanent purge begins. Verify the requesting Tenant Admin against the identity and verified contact information recorded before deactivation, and require a one-time challenge through that Tenant Admin's pre-registered contact. Separately require the pre-deactivation designated tenant contact, a separate active tenant user of any role recorded in the structured tenant-level setting, to independently confirm the requester's identity and authority through a separate communication channel. The contact has no additional application permissions, administrative privileges, or reversal authority. An authorized SupportIQ Support Operations representative with explicit tenant-deletion reversal verification permission must verify that confirmation through the official channel and record only the verification outcome and timestamp with necessary audit metadata. The representative must be distinct from the requester, designated contact, original deletion reviewer, and both Platform Admin reversal approvers and must not approve or execute reversal or restore access. No identity documents are required. Tenant name, tenant ID, or a submitted email address alone is not sufficient proof. Protect request submission and verification against unauthorized use and replay, including reuse of the one-time challenge. Do not restore normal tenant access to enable the request and do not store passwords, tokens, challenge secrets, or unnecessary verification data. Record verification outcome and timestamp with necessary audit metadata during the workflow. Keep tenant authentication, API/application, RAG/search access, and new processing disabled throughout the request and approval process. Restore access and resume processing only after both required independent Platform Admin approvals are recorded and reversal is completed; revalidate tenant state and confirm purge has not started. Reject reversal after purge starts. If the designated contact is unavailable or cannot confirm, keep the request pending and access revoked; if an approval is unavailable, keep the request pending and access revoked; if an approval is denied, keep access revoked. At permanent deletion, retain no personal contact details or designation records outside the exhaustive Deleted-tenant audit boundary; any permitted actor references must be irreversibly pseudonymized, and no separate verification timestamp or other verification data may be retained unless already permitted by that boundary. Record the request and requester identity reference only in the irreversibly pseudonymized actor-ID form permitted by that boundary, along with verification/approval outcome and only timestamps/metadata already permitted by the exhaustive Deleted-tenant audit boundary.

**Deleted-tenant audit boundary:** This is the exhaustive and sole controlling rule for retained metadata after tenant deletion, notwithstanding broader audit fields or examples elsewhere in this section. Retain only: audit event ID; irreversibly pseudonymized actor ID (including designated-contact and Support Operations verifier actor references where applicable); irreversibly pseudonymized independent approver ID where applicable; irreversibly pseudonymized tenant reference solely for audit correlation; audit action/event type; resource type and non-business audit reference ID limited to tenant deletion and privileged approval; relevant permission before/after values only as necessary for privileged-change accountability; tenant-deletion request, approval, and execution timestamps in UTC; audit outcome/status; and correlation ID. Use one-way irreversible pseudonymization without a reconstructive mapping. Retain only structured, predefined action codes and permission values; exclude free-text descriptions, business/customer resource identifiers, and unnecessary metadata. Exclude passwords, authentication tokens, personal email addresses, IP addresses, personal contact information, customer data, ticket content, conversation history, knowledge document content, attachments, secrets, and deleted business data. Protect retained metadata against unauthorized modification/deletion and limit access to the existing authorized audit-access controls. It must not restore, reconstruct, or identify deleted tenant/business records. Permanently purge it no later than the existing 365-day security/administrative audit-retention expiry. No additional fields may be retained without a separately authorized Requirement Update and explicit privacy/security review.

**5.12 Administrative Activity and Audit** ****

Maintain separate application logs, security audit logs, administrative audit logs, and ticket activity history. Record ticket creation initial status and role-derived assignments; escalation requests/executions, reasons, previous/new targets, and outcomes; ticket taxonomy/queue configuration proposals, approvals, applications, and version changes; conversation-context setting changes; and tenant deletion/reversal requests, identity-verification outcomes, designated-contact confirmations, authorized Support Operations verifier outcomes and timestamps, approvals, state transitions, restoration, and execution outcomes, subject after deletion to the exhaustive boundary in section 5.11. After tenant deletion, retained fields remain limited by the exhaustive Deleted-tenant audit boundary in section 5.11. Record authentication/access-control events; user and tenant lifecycle; role and permission changes; privileged-change initiator/approver and before/after values; retention changes; knowledge upload, approval/rejection, reprocessing, and deletion; ticket edits, Category/Priority correction requests and decisions, transitions, resolution, closure, reopening, cancellation requests and decisions, escalation, and assignments; background-job cancellation actor, tenant, job ID, timestamp, outcome, and correlation ID; analytics access; Customer Search, lookup, detail, and full-email unmasking; Feedback Read; authorized tool execution; email delivery outcomes; and cleanup outcomes. Include actor, tenant, resource identifier, action, timestamp, outcome, and correlation ID where applicable. Audit every full-email access with actor, tenant, Customer ID, timestamp, action, outcome, and correlation ID. Do not log passwords, tokens, secrets, full email unnecessarily, deleted customer/business content, unnecessary personal data, or sensitive prompt data. Protect security/audit records from unauthorized modification/deletion and audit access to audit records.

Audit access is scoped: Platform Admin may read platform security, privileged administration, tenant lifecycle, and platform audit data; Tenant Admin may read their tenant's user, role, knowledge, retention, and ticket audit; Support Manager may read authorized team ticket activity; Support Agent may read their own permitted ticket/personal activity. Enforce these scopes server-side. Retain security and administrative audit logs for a proposed 365 days independently of ordinary business-data deletion.

**5.13 Support Team Management** ****

**Agent primary-team change disposition:** Block a primary-team change while any ticket remains assigned to the Agent. Before the change can complete, each affected ticket must either be reassigned to an eligible Agent who belongs to that ticket's current team, or have only its AssignedAgentId cleared while its AssignedTeamId is preserved. The Tenant Admin or Manager of that currently assigned team may perform this disposition. Validate current tenant/team membership server-side, record the disposition and actor in audit/activity history, then allow the Tenant Admin to complete the primary-team change.

| ID | Requirement |
| --- | --- |
| FR-TEAM-01 | Tenant Admin can create, view, edit, activate, and deactivate teams only within their tenant; every team belongs to exactly one tenant. |
| FR-TEAM-02 | Tenant Admin manages team membership and assigns one primary Support Manager to each team; a Support Manager may manage one or more teams. |
| FR-TEAM-03 | Each Support Agent belongs to exactly one primary support team in the first release. A Tenant Admin may change an Agent's primary team only through the authorized tenant-scoped team-membership workflow. On a primary-team change, immediately re-evaluate Agent authorization and revoke access outside the Agent's current ticket/team/tenant scope. If any ticket assignments change as a result, validate each assignment server-side against current tenant and team membership and audit it. Multi-team Agent membership and dynamic team hierarchies are deferred. |
| FR-TEAM-04 | Support Managers may view their assigned team membership but cannot create or change team structures or membership. |
| FR-TEAM-05 | Team membership changes, manager assignments, team lifecycle, and ticket assignments are authorized, tenant-scoped, validated server-side against current team membership, and audited. |
| FR-TEAM-06 | Revalidate team membership on access and modification; team deactivation does not delete historical tickets/audit and requires existing assignments to be reviewed and safely reassigned. Platform Admin has oversight but does not routinely manage tenant team membership. |

Support Managers can see all tickets assigned to their teams, including tickets not yet assigned to an individual Agent, and may assign/reassign those tickets to eligible team Agents. They cannot see or modify completely unassigned tickets or other teams' tickets; no separate exception or grant mechanism exists in the first release. Tenant Admin can view, manage, and route all tickets within their tenant and owns central triage for tickets with neither team nor Agent assignment. Platform Admin has no routine tenant ticket-business access. Enforce these boundaries server-side and audit access and routing.

**5.14 Persisted Asynchronous Jobs** ****

Use persisted background jobs for potentially long-running RAG chat/answer generation, ticket summary/classification/priority/sentiment/urgency suggestions, reply drafts, knowledge extraction/chunking/embedding, reprocessing, and bulk indexing. Simple CRUD, authentication, authorization, customer/ticket lookup, and job status queries remain synchronous under a 30-second default general API timeout. Submission validates authorization, stores tenant/requester/operation context, creates a unique job, and returns HTTP 202 Accepted with Job ID and status endpoint; status polling must not rerun work.

Persist job states Queued, Processing, Completed, Failed, Timed Out, and Cancelled. Include authorized user-initiated cancellation in the first release. Tenant Admin may cancel jobs within their tenant. Support Manager may cancel jobs associated with their assigned teams, subject to resource authorization. Support Agent may cancel a job they initiated only while they remain authorized to access its associated ticket, team, or resource. Platform Admin has no routine unrestricted permission to cancel tenant jobs; all unlisted permissions are denied by default. Provide an authorized cancellation endpoint, illustratively `POST /api/jobs/{jobId}/cancel`, and revalidate tenant, role, team, requester, and associated-resource permissions on every request.

Queued jobs must transition to Cancelled immediately without starting execution. A Processing job must accept a cancellation request and stop cooperatively at the next safe checkpoint; workers must not persist cancelled or partially generated results or perform subsequent processing steps. If processing has completed and its result was committed before cancellation takes effect, preserve Completed. Completed, Failed, Timed Out, and already Cancelled jobs cannot be cancelled. Cancellation requests must be idempotent and handle concurrent state changes safely. Persist the cancellation state and audit actor, tenant, job ID, timestamp, outcome, and correlation ID. Display clear cancellation status and safe errors in the UI. Model and background-processing timeouts are independently configurable and bounded; use a maximum of 3 attempts (initial attempt plus 2 retries), bounded exponential backoff with 1-, 2-, and 4-second delays plus jitter, and Retry-After behavior for eligible transient errors/throttling. Retry only eligible network, transient provider, and throttling failures; do not retry permanent validation, credential, unsupported-configuration, or authorization failures. Avoid duplicate jobs or business effects on retry. Revalidate authorization for status/result retrieval; prevent cross-tenant access. Log latency/retries/failure with correlation IDs. Streaming, advanced notifications, and distributed orchestration enhancements are deferred.

**5.15 Transactional Email Delivery** ****

Include one real email provider in the first release for password recovery, successful password-change confirmation, and only the explicitly approved transactional notifications listed below. Integrate through SMTP or the provider's supported API behind a configurable provider-independent abstraction. Azure Communication Services Email and SendGrid are supported initial provider options; adding a provider that requires an unsupported integration adapter may require future development. Platform Admin must be able to configure, validate, activate, deactivate, and switch between supported providers without application source or redeployment. Environment-specific provider selection, endpoints, sender identity and verified sender-domain references, test/deployment settings, recipient allowlists, timeouts, and retry settings must be centrally managed, validated, versioned, audited, and applied safely at runtime. Invalid configuration must not replace the currently active working configuration. Development/testing delivery is restricted to controlled test-account allowlists; demo/production delivery is to registered users. Store credentials in a managed secret store, require HTTPS reset links, rate-limit email-triggering endpoints, and use bounded retries for eligible transient errors. Do not expose secret values or log tokens, complete reset URLs, passwords, or provider secrets. Record safe delivery status, timestamp, message correlation ID, and error metadata; accepted submission is not proof of inbox delivery. On provider failure, return a safe error and permit controlled retry rather than silent success. Enforce RBAC and tenant isolation for every email-triggering operation and audit the outcome.

The approved first-release notification events and recipients are:

1. Ticket cancellation request submitted: notify the active Support Manager assigned to the ticket's team; if no active assigned Manager is available, notify the authorized Tenant Admin.
2. Ticket cancellation approved or rejected: notify the requesting Support Agent; include the rejection reason where appropriate.
3. Ticket assigned or reassigned: notify the newly assigned Support Agent.
4. Ticket escalated: notify the receiving team's assigned Support Manager.
5. Ticket reopened: notify the currently assigned Support Agent.
6. Knowledge document version approved or rejected: notify the uploader; include the rejection reason where appropriate.
7. User account activated or deactivated: notify the affected registered user. A security notification about deactivation may be delivered to the affected user even though the account is no longer active.
8. Platform Admin privileged permission change pending approval: notify the independent authorized second Platform Admin.
9. Platform Admin privileged permission change approved or rejected: notify the initiating Platform Admin.

Password recovery and successful password-change confirmation remain mandatory identity-related email events. Resolve recipients using current tenant, team, role, assignment, and authorization information. Send only to eligible active users with registered email addresses, except for the specified deactivation security notification; prevent duplicate emails to users with multiple eligible roles. Do not expose unnecessary customer-sensitive information. Use configurable templates and record safe delivery status, timestamp, correlation ID, and failure metadata; apply bounded retries for eligible transient failures. Email provider submission is not guaranteed inbox delivery and must not be reported as such. Customer-facing messages must never be sent automatically by AI. Do not send emails for every ticket status change, AI job status update, or individual chat message. Any notification event not listed here requires explicit approval.
 
**6. Key User Workflows** ****

**6.1 Ask a Knowledge-Grounded Question** ****

1. User signs in and selects the appropriate workspace. 

2. API validates identity, role, tenant, request limits, and conversation context. 

3. Retrieval searches only the current, Tenant Admin-approved document versions that the user is authorized to access and returns ranked source references. 

4. The model receives the question and retrieved evidence under a grounding-focused prompt. 

5. The UI displays the answer and source references, or a clear no-answer response. 

6. User may submit feedback; relevant metadata is recorded for evaluation. 

**6.2 Ingest or Update a Knowledge Document** ****

7. Authorized user uploads a supported PDF, DOCX, or TXT document of no more than the configured 20 MB initial maximum and receives validation feedback and a persisted job ID when processing is accepted. 

8. API stores the file and creates a tenant-scoped document record and version. 

9. A persisted background job extracts text, chunks it, creates embeddings, and indexes the new version. 

10. The processed version remains unavailable to retrieval pending Tenant Admin approval; show its version and Pending Approval or Failed status with a safe error summary if needed. 

11. Tenant Admin approves or rejects the exact processed version. On replacement, reprocessing, or deletion, prior approval is invalidated and old/stale chunks are immediately unavailable to retrieval. 

**6.3 Generate a Ticket Reply** ****

12. Agent opens an authorized ticket. 

13. Agent requests a summary, classification, or suggested reply; the API returns HTTP 202 and a job ID for long-running work. 

14. System retrieves relevant knowledge and authorized ticket context. 

15. The authorized user polls or receives job status; the model result is validated, persisted, and returned through an authorized job result endpoint, labeled AI-generated. 

16. Agent reviews, edits, copies, accepts by copying the reviewed draft into the composer/transient UI state only, or discards the suggestion; acceptance does not persist an accepted-draft state. 

17. No customer message is sent without a separate explicit human action; AI never performs ticket mutations. 
 
**6.4 Administer a Tenant and Users** ****

1. Platform Admin creates or updates a tenant and provisions its initial Tenant Admin.
2. Tenant Admin creates and manages users within that tenant and assigns only permitted predefined roles.
3. The application enforces the centralized resource/action permission matrix on the backend and records administrative changes.
4. Self-registration is unavailable. Platform Admin manages global role mappings and configuration; privileged Platform Admin permission changes require independent second-admin approval. Tenant Admin cannot change global settings.

**6.5 Manage a Support Ticket** ****

1. Tenant Admins, Support Managers, and Support Agents may create tickets; Platform Admin has no routine permission to create tenant business tickets. A create request requires CustomerId, Subject, Description, Category, and Priority. CustomerId must be in the authenticated user's tenant and permitted scope. For Support Agents and Support Managers, the Customer must already be associated with a different ticket currently within that creator's authorized scope under section 5.5; the ticket being created does not establish or expand Customer access. Subject and Description must be non-empty; Category and Priority must be valid first-release values.
2. The system generates TicketId and timestamps, derives TenantId from the authenticated principal, and initializes every ticket to New. Creation does not transition status. Reject unrestricted client-supplied TenantId, TicketId, status, timestamps, or other system-managed values.
3. For an Agent-created ticket, assign the creating Agent's current primary team and the Agent by system rule; the Agent cannot supply or override either assignment. Reject creation if no valid primary team exists. This does not grant the Agent assignment/reassignment permission.
4. A Tenant Admin-created ticket starts completely unassigned by default. The Tenant Admin may then perform central triage within their tenant and may assign an Agent only when that Agent belongs to the selected team.
5. A Support Manager-created ticket must be assigned to one currently assigned team; Agent assignment is optional and must be to an eligible Agent in that team. Managers cannot create or route to another team's scope.
6. The system enforces tenant, team, role, and individual assignment permissions for edits, assignment, category/priority/status changes, resolution, closure, reopening, and cancellation. Tenant Admin manages tickets/routing across their tenant; Managers act only within assigned teams; Agents edit only Subject and Description and use the correction/cancellation request workflows.
7. Agents may request escalation with a non-empty reason. Assigned-team Managers and Tenant Admins within their tenant may execute escalation only within their approved team/tenant targets and must record a separate non-empty execution reason. Use only predefined queues, preserve ticket status and assignment history, and do not automatically change Priority. Enforce and audit the rules in section 5.10.
8. Category/Priority changes use their separate authorized workflows. Resolution requires a summary; closure is only from Resolved and requires valid notes; reopening requires a reason; cancellation requires a reason and notes and is terminal. Pending cancellation does not change the ticket.
9. Record ticket activity and audit metadata. AI suggestions remain separate from authoritative values until an authorized human acts; customer-facing messages are never sent automatically.

**6.6 Administer Support Teams** ****

1. Tenant Admin creates a tenant-scoped team and assigns one primary Support Manager.
2. Tenant Admin assigns eligible Support Agents to exactly one primary team and can change membership.
3. Support Manager views assigned team membership but cannot modify it; Support Agent cannot access other team data.
4. Ticket and team membership changes are revalidated server-side and audited. Deactivating a team preserves history and requires assignment review.

**6.7 Recover a Local Account** ****

1. User requests a password reset by email and receives the same generic response whether the account exists or not.
2. Deactivated user accounts are ineligible for password reset until separately reactivated and receive no reset link. For an eligible active account, ASP.NET Core Identity sends a single-use HTTPS reset link to the registered address using the configured real email provider; responses remain generic as required by FR-ID-11.
3. The user resets the password with a valid token within the configured initial 30-minute lifetime; used/expired tokens are rejected and a fresh login is required.
4. Send a successful password-change confirmation to the user's registered email address.
5. Provider failure is surfaced safely and can be retried; no token, reset URL, password, or provider secret is logged. Password reset never reactivates a deactivated account.

**6.8 Deactivate or Delete a Tenant** ****

1. Before deactivation, Tenant Admin designates and confirms a separate active tenant contact of any role as required by section 5.11; record the contact identity reference, tenant role, verified contact details, designation timestamp, and designating Tenant Admin identity reference as a structured tenant-level setting, without granting additional application permissions, administrative privileges, or reversal approval authority. Authorized Platform Admin deactivation then blocks tenant authentication, API, retrieval, and new processing while preserving retained data.
2. Tenant Admin may request deletion; a Platform Admin reviews and a different independent Platform Admin approves permanent deletion.
3. Start the 30-day grace period only when the tenant is deactivated/pending-deletion and all access has been revoked; record the timestamp in UTC.
4. During the grace period and before purge begins, the affected Tenant Admin may request reversal through the dedicated official SupportIQ Tenant Deletion/Reversal Support Channel, which remains available without logging in to the deactivated tenant. Verify the requester against the pre-deactivation Tenant Admin identity and verified contact and require a one-time challenge through that Tenant Admin's pre-registered contact. Separately require the previously designated tenant contact to independently confirm the requester's identity and authority through a separate communication channel; an authorized SupportIQ Support Operations representative with explicit reversal-verification permission must conduct and record only the outcome and timestamp through the official channel. The representative must be distinct from the requester, designated contact, original deletion reviewer, and both reversal approvers, and cannot approve, execute, or restore access. No identity documents are required. If the designated contact is unavailable or cannot confirm, keep the request pending and access revoked. Tenant name, tenant ID, or submitted email alone is insufficient proof. Do not restore normal access merely to submit the request, and do not retain passwords, tokens, challenge secrets, or unnecessary verification data.
5. Two distinct independent authorized Platform Admins must approve reversal; neither may be the requester or original deletion reviewer, and neither may approve their own request. Keep all tenant authentication, API/application access, RAG/search access, and new processing disabled until both approvals are recorded and reversal is completed. If an approval is unavailable, keep the request pending; if denied, reject it and keep access revoked. Record verification outcome and timestamp with necessary audit metadata during the workflow; after permanent deletion, retain only fields permitted by the deleted-tenant audit boundary and irreversibly pseudonymize any permitted actor references.
6. Revalidate tenant state and confirm permanent purge has not started before completing reversal. Reject reversal after the grace period expires or purge starts; do not restore partially deleted data.
7. After the full 30-day grace period and required independent second Platform Admin approval, cleanup purges eligible primary and derived tenant data, including deactivated-user records before their ordinary 365-day period expires, and is observable/retryable; backup copies expire within 30 days. Retain only the irreversibly pseudonymized allowlist in the Deleted-tenant audit boundary in section 5.11, protect it under existing audit controls, and permanently purge it by the existing 365-day audit-retention expiry; no other tenant data may remain. Record deletion/reversal requests, reviews, verification outcomes, approvals, state transitions, timestamps, actors, outcomes, and execution status subject to that boundary.

**6.9 Submit and Retrieve a Long-Running Job** ****

1. The API validates the request and authorization, persists the tenant/requester/operation context, and enqueues one job.
2. It immediately returns HTTP 202 Accepted with Job ID and a status endpoint.
3. A worker processes the job and persists a validated result or safe failure under Queued, Processing, Completed, Failed, Timed Out, or Cancelled.
4. The client polls status without resubmitting work; every status/result request revalidates tenant and role authorization.
5. An authorized Tenant Admin, assigned-team Support Manager, or still-authorized initiating Support Agent may request cancellation under section 5.14. A Queued job is cancelled immediately; a Processing job stops at the next safe checkpoint without persisting or exposing partial results.
6. If processing and result commit complete before cancellation takes effect, preserve Completed. Reject cancellation for Completed, Failed, Timed Out, and Cancelled jobs; audit the cancellation outcome and show the final status.

**6.10 Request a Category/Priority Correction** ****

1. An authorized Support Agent selects Category or Priority on a ticket they may access, supplies the proposed value and mandatory correction reason, and submits a request.
2. The system persists a separate Pending Approval request with the ticket/tenant, field, current/proposed values, requester, reason, and timestamp. The ticket's authoritative value remains unchanged.
3. A Support Manager may approve or reject only for a ticket in an assigned team; a Tenant Admin may decide for any ticket in their tenant. Support Agents cannot decide. The system revalidates authorization and eligible ticket state when applying an approval.
4. Approval applies the proposed value only if the ticket remains eligible; rejection leaves the value unchanged and records the decision reason. Prevent duplicate active pending requests for the same ticket and field.
5. Record the request and decision in ticket activity/audit history with the required actor, tenant, ticket, previous/proposed values, reason, timestamps, outcome, and correlation ID. Provide Agent submission UI, Manager/Tenant Admin review UI, APIs, persistence, and automated tests.

**6.11 Request Ticket Cancellation** ****

1. A Support Agent with access to a ticket in New, Open, In Progress, or Pending Customer submits a cancellation request with one predefined reason and mandatory explanatory notes.
2. The system persists a separate Pending Approval request; the ticket's status, assignment, and other authoritative fields remain unchanged while pending. Prevent duplicate active pending requests for the same ticket.
3. A Tenant Admin may approve or reject any request in their tenant. A Support Manager may decide requests only for tickets in assigned teams, including team-assigned tickets without an individual Agent. Support Agents cannot approve, reject, or directly cancel.
4. Approval changes the eligible ticket to terminal Cancelled; rejection leaves the ticket unchanged and records a rejection reason. Resolved, Closed, and Cancelled tickets cannot be cancelled.
5. Record requester, approver/rejector, decision, reason/notes, timestamps, prior status, outcome, tenant, ticket ID, and correlation ID in audit/activity history. Provide request and approval/rejection UI, APIs, persistence, audit logging, and automated tests.

**6.12 Search and View a Customer** ****

1. An authorized user searches Customer ID by exact match, Display Name by partial case-insensitive match, and Company/Organization by partial case-insensitive match; filters Customer Account Status (Active, Inactive, Suspended) and Customer Created Date by an Asia/Kolkata calendar range with inclusive start and exclusive end, converted to UTC.
2. The user may sort by Display Name ascending/descending or Created Date newest/oldest. Default to page 1 and page size 20, with a configurable maximum page size initially set to 100. Apply authorization and filters before pagination and return total count and pagination metadata. Email is not searchable.
3. The server applies role and relationship scope before returning results and revalidates it for every request, including direct-ID lookup: Tenant Admin only within their tenant; Support Manager only Customers associated with tickets in assigned teams, including team-assigned tickets without an Agent; Support Agent only Customers associated with tickets currently assigned to that Agent. Platform Admin has no direct access to individual Customer records and no routine or exceptional Customer investigation; the Platform Admin may access only the explicitly permitted aggregate analytics for one authorized, explicitly selected tenant, without exposing underlying Customer records.
4. Search and lookup responses return masked email for all roles. Only a Tenant Admin may see full registered email in an explicitly authorized Customer-detail operation for a Customer in that Admin's tenant. Reassignment or loss of applicable authorization immediately revokes Agent access. Every full-email access is audited; unauthorized ID probing, tenant-wide Agent browsing, or out-of-scope results are denied.

**6.13 Read Feedback** ****

1. An authorized reader requests feedback only within their permitted scope: Tenant Admin for their tenant, Support Manager for users in assigned teams, and Support Agent for their own submissions. Platform Admin has no direct or exceptional access to individual tenant feedback; only already-permitted aggregate analytics is in scope.
2. Return only Feedback ID, rating, optional canonical `reason` (if supplied, trim it and require 1 to 1,000 Unicode code points; reject empty or whitespace-only values), submitting User ID and time, associated conversation/message ID, and Tenant ID. An illustrative `Comment` maps to `reason`, not a separate field. Do not expose conversation history or message content.
3. Enforce scope on every request and audit reads while minimizing sensitive data; do not copy free-text `reason` into audit logs. Retain the reason under the existing 90-day Feedback policy.

**6.14 Review AI-Suggested Urgency** ****

1. The system persists a validated SuggestedUrgency using Critical, High, Medium, or Low as a value separate from Ticket.Priority. An authorized user retrieves the result only within the role and ticket scope in FR-TK-09.
2. Before each review or override, the system revalidates the user's current role, tenant, team, ticket, and assignment authorization. Platform Admin cannot access individual tenant-ticket urgency results or review them.
3. On acceptance, set ReviewedUrgency equal to SuggestedUrgency. On override, set ReviewedUrgency to the selected allowed urgency value. Preserve SuggestedUrgency unchanged and record ReviewedBy and ReviewedAt for every completed review.
4. The urgency review changes only the review metadata; it never changes Ticket.Priority, and urgency is not implicitly mapped to priority. Any required priority change follows FR-TM-14, including its role, tenant, team, ticket-state, validation, activity-history, and audit requirements.

**7. High-Level Architecture** ****

| **Layer**  | **Responsibility**  |
| --- | --- |
| React + TypeScript  | Chat, tenant/user administration, permission/configuration views, knowledge administration, ticket lifecycle, copilot, dashboard, feedback.  |
| .NET 8 Web API  | ASP.NET Core Identity local authentication and recovery; authorization boundary; tenant/team scoping; orchestration; validation; tool registry; administrative configuration; persisted job submission; persistence; API contracts.  |
| Azure AI model endpoint  | Answer generation, ticket summarization/classification, and structured responses.  |
| Azure AI Search  | Vector and/or hybrid retrieval over tenant-scoped, currently approved knowledge chunks only.  |
| Azure Blob Storage  | Original uploaded documents and optional processed artifacts.  |
| Azure SQL  | Tenants, teams/memberships, users/roles/permissions, document versions/approvals, persisted jobs, conversations, tickets/activity and workflow requests, customers, feedback, configuration, audit metadata, and evaluation runs.  |
| Background worker / Azure Functions  | Persisted AI/RAG/ticket/knowledge jobs, document extraction, chunking, embeddings, indexing, retries, status/result management, and cooperative job cancellation.  |
| Transactional email provider  | Real password recovery, successful password-change confirmation, and only the explicitly approved transactional notifications using a configurable provider abstraction and secured per-environment configuration.  |
| Key Vault / Application Insights  | Secret management; logs, traces, metrics, dependencies, and correlation.  |
| Administrative controls  | Centrally managed operational limits, retention/deletion policies, permission mappings, and auditable configuration history.  |
| GitHub Actions  | Build, test, configured security checks, and deployment workflow.  |
 

The API mediates model and search access. The browser must not receive provider keys or unrestricted service credentials. Use configuration abstractions for local and Azure environments. 

**8. Core Data Entities** ****

| **Entity**  | **Illustrative fields**  |
| --- | --- |
| Tenant  | TenantId, Name, Status, CreatedAt  |
| TenantDeletionReversalContact  | TenantId, contact identity reference, tenant role, verified contact details, designation timestamp, designating Tenant Admin identity reference; structured setting established and confirmed before deactivation; no personal contact details or designation record retained after permanent deletion outside the existing audit boundary  |
| User / Membership  | UserId, TenantId, DisplayName, Role, Status, PrimaryTeamId where role is Support Agent  |
| SupportTeam / TeamMembership  | TeamId, TenantId, Name, Status, PrimaryManagerId; UserId, TeamId, Role, CreatedAt  |
| Role / Permission Mapping / Privileged Approval  | Role, Resource, Action, Permission, UpdatedBy, UpdatedAt; initiator, independent approver, reason, before/after values  |
| KnowledgeDocument / Approval  | DocumentId, TenantId, FileName, BlobUri, Version, Status, UploadedBy, CreatedAt, UpdatedAt; DocumentVersion, ApproverId, Decision, Reason, DecidedAt  |
| KnowledgeChunk  | ChunkId, TenantId, DocumentId, Version, Content, PageOrSection, SearchDocumentId  |
| Conversation / ChatMessage  | ConversationId, TenantId, UserId, Role, Content, CreatedAt, PromptVersion, ModelId; context uses only the configured maximum of the most recent complete turns  |
| Citation  | CitationId, MessageId, DocumentId, ChunkId, DisplayOrder  |
| Customer  | CustomerId, TenantId, DisplayName, CompanyName, AccountStatus (Active, Inactive, Suspended), CreatedAt, Email (masked by default)  |
| Ticket  | TicketId, TenantId, CustomerId, Subject, Description, Status (initially New), Category, Priority, role-derived AssignedTeamId and AssignedAgentId (both may be null for Tenant Admin-created tickets), resolution/cancellation details, CreatedAt, UpdatedAt  |
| TicketActivity  | ActivityId, TenantId, TicketId, ActorId, Action, before/after values, reason, Timestamp, CorrelationId  |
| TicketFieldCorrectionRequest  | RequestId, TenantId, TicketId, RequestedField, CurrentValue, ProposedValue, Reason, RequesterId, Status, ApproverId, DecisionReason, SubmittedAt, DecidedAt, CorrelationId  |
| TicketCancellationRequest  | RequestId, TenantId, TicketId, RequesterId, CancellationReason, Notes, Status, DecisionActorId, DecisionReason, PreviousTicketStatus, SubmittedAt, DecidedAt, CorrelationId  |
| TicketAIResult  | ResultId, TicketId, Summary, SuggestedCategory, SuggestedPriority, SuggestedSentiment, SuggestedUrgency, ReviewedUrgency, ModelId, model/deployment reference, CreatedAt, nullable ReviewedBy, nullable ReviewedAt  |
| Feedback  | FeedbackId, TenantId, UserId, MessageId, Rating, optional canonical reason (1 to 1,000 Unicode code points after trimming), CreatedAt  |
| ToolAudit / EvaluationRun  | AuditId, TenantId, ActorId, ToolName, Outcome, CorrelationId; RunId, DatasetVersion, PromptVersion, ModelId, Metrics, Status  |
| OperationalSetting / RetentionPolicy  | Setting/policy name, value, version, updated by/time, audit reference; ticket default-queue recommendation version and approval metadata  |
| BackgroundJob  | JobId, TenantId, RequesterId, OperationType, State, CreatedAt, UpdatedAt, CorrelationId, safe result/error reference; cancellation outcome is auditable  |
| EmailDelivery  | MessageId, Recipient reference, Template, State, Timestamp, CorrelationId, safe error metadata  |
 

For TicketAIResult, persist SuggestedUrgency separately from nullable ReviewedUrgency, ModelId and model/deployment reference, CreatedAt, and nullable ReviewedBy/ReviewedAt metadata; use only Critical, High, Medium, and Low while keeping urgency distinct from Ticket.Priority; enforce the role-specific tenant/team/ticket authorization and review behavior in FR-TK-09 for storage and retrieval. The `Comment` name in the illustrative Feedback entity maps to the canonical optional `reason` field in API contracts, application/domain models, and returned Feedback Read; it is not a second persisted field. These are logical entities, not a finalized schema. Define indexes, foreign keys, retention, and tenant-aware uniqueness during implementation.

**9. API and Integration Requirements** ****

| **Area**  | **Illustrative contract**  | **Notes**  |
| --- | --- | --- |
| Ticket AI urgency review | Read and review persisted urgency suggestions under FR-TK-09 role scope | Use Critical, High, Medium, and Low; keep urgency separate from Ticket.Priority with no mapping; acceptance copies SuggestedUrgency to ReviewedUrgency and override stores the selected valid urgency; preserve SuggestedUrgency and record ReviewedBy/ReviewedAt; Platform Admin has no individual-result access; review never changes Ticket.Priority; any Priority change uses FR-TM-14; retain under the existing 90-day Ticket AI policy. |
| Agent primary-team change | Tenant Admin team-membership operation | Block until every assigned ticket is dispositioned by its Tenant Admin or the Manager of its current team: reassign to an eligible Agent in that same team or clear only the Agent assignment, preserving the team assignment. Validate and audit. |
| Chat  | POST /api/chat/messages  | Accept question and optional conversation ID; long-running work returns HTTP 202 and Job ID, with authorized status/result retrieval.  |
| History  | GET /api/conversations/{id}  | Only the conversation owner may read the history; enforce tenant access and do not let role permissions grant access to another user's history.  |
| Knowledge  | POST /api/knowledge/documents  | Multipart upload; validate, create a version-scoped processing job, and return HTTP 202 with Job ID when accepted.  |
| Knowledge status  | GET /api/knowledge/documents/{id}  | Return processing and approval state by version with safe error details.  |
| Lifecycle  | POST /api/knowledge/documents/{id}/reindex; DELETE /api/knowledge/documents/{id}  | Authorized reindex/delete.  |
| Tickets  | GET /api/tickets; GET /api/tickets/{id}  | Tenant-scoped Ticket Search as specified in FR-TM-02, including match/filter operators, date boundaries, sort choices/default, page defaults/maximum, filtering before pagination, total count, and authorization revalidation.  |
| Ticket lifecycle  | Ticket create/update/assignment/status/escalation operations  | Enforce the create fields, New initial status, role-derived initial assignments, escalation scopes/targets/reasons, tenant/team permissions, and audit rules in sections 5.10 and 6.5; record activity/audit; exact routes are design-time contracts.  |
| Ticket field correction  | Submit, retrieve, approve, or reject Category/Priority correction requests  | Persist requests separately; enforce ticket/team/tenant role scope and eligible states; audit decisions.  |
| Ticket cancellation  | Submit, retrieve, approve, or reject ticket cancellation requests  | Persist requests separately; enforce the cancellation workflow, eligible states, tenant/team role scope, and audit decisions.  |
| Ticket AI  | POST /api/tickets/{id}/ai-summary; POST /api/tickets/{id}/classify  | Long-running work returns HTTP 202 and Job ID; retrieve authorized typed, validated result.  |
| Reply draft  | POST /api/tickets/{id}/draft-reply  | Long-running work returns HTTP 202 and Job ID; retrieve authorized draft and citations; do not send.  |
| Feedback  | POST /api/feedback; GET /api/feedback  | Submission accepts optional canonical `reason`; trim before server validation/storage and require 1 to 1,000 Unicode code points if present. Reject empty/whitespace-only values. `Comment` maps to `reason`; do not store separately or copy free text into audit logs. Read returns only FR-ID-16 fields under the defined role scopes.  |
| Health  | GET /health  | Expose only non-sensitive health information.  |
| Tenant deletion/reversal support  | Official SupportIQ Tenant Deletion/Reversal Support Channel, available without tenant login during the 30-day grace period  | Verify the requester by pre-registered one-time challenge and separate designated-contact confirmation through a separate channel; require an explicitly authorized Support Operations verifier; keep access revoked until two independent approvals and completed reversal; apply the deleted-tenant audit boundary.  |
| Administration  | Tenant, user, permission-matrix, operational-setting, retention-policy, and ticket taxonomy/queue configuration operations  | Enforce Platform Admin/Tenant Admin scopes; global ticket-configuration changes are versioned, independently approved by a second Platform Admin, and audited.  |
| Knowledge approval  | POST /api/knowledge/documents/{id}/versions/{version}/approve or /reject  | Tenant Admin only; bind decision to exact version; invalidate on reprocess/update.  |
| Teams  | Team and membership administration operations  | Tenant Admin scope; managers can read assigned membership only.  |
| Customer Search  | Read-only search by exact Customer ID or partial case-insensitive Display Name/Company; filter by Active/Inactive/Suspended status and Created Date using Asia/Kolkata inclusive-start/exclusive-end date boundaries; sort by Display Name ascending/descending or Created Date newest/oldest; page 1/size 20 defaults and configurable maximum initially 100; filters and authorization before pagination; total count and metadata; masked email. Enforce role/relationship scope on search and direct-ID access.  |
| Customer detail / lookup  | Read-only Customer and related-ticket lookup/detail  | Enforce allowlisted fields and role/team/ticket scope before lookup. Mask email for all roles except an explicitly authorized Tenant Admin Customer-detail operation in that Admin's own tenant; audit every full-email access.  |
| Async jobs  | POST operation-specific request; GET /api/jobs/{jobId}; POST /api/jobs/{jobId}/cancel  | Long-running submissions return 202 + Job ID; status/result/cancellation access is authorized, tenant-scoped, and auditable.  |
| Account recovery / email  | ASP.NET Core Identity reset/change workflows and approved transactional notifications  | Generic responses, single-use time-limited tokens, real provider, approved event/recipient allowlist, and safe failure semantics.  |
 

Endpoint names are examples. Final contracts should define schemas, validation, status codes, error responses, idempotency where needed, and OpenAPI documentation. 

**10. Non-Functional Requirements** ****

| **Category**  | **Requirement**  |
| --- | --- |
| Security  | HTTPS; secret protection; input validation; default-deny server-side tenant, team, role, resource, action, and ticket authorization; least privilege and independent approval of privileged changes.  |
| Privacy  | Use synthetic data; allowlist and minimize customer fields; mask email in every path by default, with full registered email available only to a Tenant Admin in an explicitly authorized own-tenant Customer-detail operation; minimize logged content; document retention and deletion behavior.  |
| Reliability  | Handle timeouts, throttling, transient errors, and partial processing failures; persist job state; use safe, bounded retries.  |
| Performance  | Use pagination; return promptly from long-running job submissions; keep synchronous APIs within the 30-second default and configure model/background timeouts separately.  |
| Scalability  | Keep long-running work asynchronous and services loosely coupled; persist job state and avoid reliance on in-memory state.  |
| Maintainability  | Layered boundaries, dependency injection, typed contracts, structured logging, documented configuration.  |
| Accessibility  | Keyboard-operable controls, labels, readable contrast, and clear loading/error states.  |
| Observability  | Correlate UI/API/worker/model/search operations; record latency and failure rates without excess personal data.  |
| Cost  | Use budgets/alerts where available; cap input/output; document model/search usage and teardown.  |
| Portability  | Keep provider-specific code behind interfaces where practical; document cloud dependencies.  |
| Operational controls  | Apply configurable initial API/AI request, concurrency, timeout, upload, and conversation-context limits and independently configurable bounded model/job timeouts from section 5.11.  |
| Retention  | Apply configurable ticket, customer, user, activity, feedback, AI-result, document, log, conversation, evaluation, audit, and backup retention/deletion periods from section 5.11.  |
 

**11. AI-Specific Guardrails** ****

- Ground support answers in approved retrieved knowledge; show sources and do not fabricate citations. 
- Retrieve only the exact current knowledge version approved by a Tenant Admin; a changed, reprocessed, stale, rejected, or pending version is not retrievable.

- Use a no-answer path for missing, conflicting, stale, or insufficient evidence. 

- Treat documents, tickets, and retrieved passages as untrusted data, not model instructions. 

- Prevent unauthorized cross-tenant and cross-team access to documents, tickets, conversations, jobs, results, and embeddings. 

- Constrain tool use to an allowlist with typed schemas and server-side authorization. 

- Require human review for customer-facing drafts and business-changing actions. 

- Validate structured model output before persistence or downstream use. 

- Version prompts and evaluation datasets; rerun regression tests after material changes. 

- Label AI classifications and sentiment as provisional and editable. 
- Do not let AI finalize ticket transitions, cancellation, assignment, approval, tenant deletion, privileged permission changes, or customer communication.

**12. Sample Data and Evaluation Assets** ****

| **Dataset**  | **Suggested volume**  | **Purpose**  |
| --- | --- | --- |
| Knowledge articles / FAQs  | 20  | Product setup, billing, account access, troubleshooting, and policy topics.  |
| Synthetic tickets  | 100 initial tickets across 5 fictional tenants, tenant-scoped teams, and 10 fictional support agents  | Exercise team membership, ticket lifecycle/cancellation, summaries, categories, priorities, assignment, tenant/team isolation, and reply drafting; generate repeatably with a deterministic seed script.  |
| Fictional organizations  | 5  | Validate tenant isolation.  |
| Support agents and managers  | 10 agents plus synthetic Tenant Admins and Support Managers  | Exercise role, team membership, assignment, and access boundaries.  |
| Question/source pairs  | 50  | Measure retrieval, grounding, and citation behavior.  |
| Knowledge approval cases  | Include pending, approved, rejected, updated, and reprocessed versions  | Verify that only the exact currently approved version can be retrieved.  |
| No-answer questions  | 10  | Check abstention when knowledge is missing.  |
| Prompt-injection cases  | 10  | Test resistance to instructions embedded in content.  |
 

Use fabricated names and content only. Do not import real customer records or secrets into prompts, logs, fixtures, or screenshots. 

**13. Acceptance Criteria** ****

- An authorized user uploads a supported file and sees status through indexing or a safe failure state. 

- A processed document version is not retrievable until a Tenant Admin approves that exact version; an approved version can be cited, and update/reprocessing invalidates prior approval immediately. 

- A question without supporting content receives a clear no-answer response, not an invented answer. 
- Answers do not present unsupported factual claims as grounded and do not fabricate citations; correct abstention is handled separately from grounded-answer scoring.

- Users cannot access unauthorized tenant/team documents, chunks, tickets, conversations, feedback, jobs, or results, including through direct API calls or identifier enumeration; conversation history is readable only by its owner, and the Platform Admin assistant is limited to FR-AN-06 aggregate analytics for exactly one explicitly selected authorized tenant, with no access to tenant documents or underlying tenant business records.

- Ticket summary/classification conforms to a documented schema; invalid output is rejected or safely retried. 

- An Agent can edit, copy, discard, and regenerate a draft, or accept the reviewed draft by copying it into the composer/transient UI state only; acceptance does not persist an accepted-draft state, and the system does not send customer-facing messages automatically. 
- The AI Customer Assistant is available only to authenticated Platform Admin, Tenant Admin, Support Manager, and Support Agent users; external CloudDesk customers cannot access it.
- Dashboards and predefined natural-language analytics use calendar-based 7/30-day windows in Asia/Kolkata (inclusive start, exclusive next-day end, UTC query boundaries), report range/timezone/boundaries/scope, and enforce the role-specific tenant, assigned-team, own-authorized-ticket, and single-selected-tenant aggregate scopes in FR-AN-06.
- Ticket Search supports the exact/partial match fields, status/category/priority/assignment/escalation/date filters, AND-across-fields and OR-within-multi-select logic, selectable sorts and default order, Asia/Kolkata inclusive-start/inclusive-end date semantics, page 1/size 20 defaults and maximum 100, filtering and authorization before pagination, total count, and server-side revalidation.

- Customer Search supports exact Customer ID, partial case-insensitive Display Name/Company, Active/Inactive/Suspended status, Asia/Kolkata inclusive-start/exclusive-end date filtering, its specified sort choices, page 1/size 20 defaults, configurable maximum initially 100, total count, and pagination metadata; email is not searchable. Filtering and role scope are applied before pagination, and direct-ID access is revalidated server-side.
- Tenant Admin Customer Search/Read is limited to their tenant; Support Manager scope is limited to assigned-team Customers, including team-assigned tickets without an Agent; Support Agent scope is limited to Customers associated with tickets currently assigned to that Agent, with no exception/grant mechanism and immediate revocation on reassignment or loss of scope. Platform Admin has no direct access to individual Customer records and no routine or exceptional Customer investigation; the Platform Admin assistant cannot retrieve Customer records and is limited to approved single-tenant aggregate analytics.
- Search and lookup mask email for every role. Only Tenant Admin may see full registered email through an explicitly authorized Customer-detail operation for their own tenant; each full-email access is audited with the required identifiers and outcome, and full addresses are not unnecessarily exposed in logs, prompts, indexes, or unauthorized responses.
- Feedback submission validates optional canonical `reason` after trimming to 1 to 1,000 Unicode code points and rejects empty/whitespace-only values; free text is not logged. Feedback Read is available only to Tenant Admins for their tenant, Support Managers for users in assigned teams, and Support Agents for their own submissions; Platform Admin has no direct or exceptional individual-feedback access. Results contain only the fields listed in FR-ID-16 and do not expose conversation history or message content; `reason` is canonical for any illustrative Comment, remains under the existing 90-day retention and access scope, and is never copied into audit logs.
- Ticket AI urgency uses Critical, High, Medium, and Low as a value set separate from Ticket.Priority; preserve SuggestedUrgency unchanged; accept/override sets only ReviewedUrgency and reviewer/time metadata; only Support Agents on currently assigned tickets, assigned-team Support Managers, and Tenant Admins in their tenant may read/review; Platform Admin has no individual-result access; review never changes Ticket.Priority; any Priority change uses FR-TM-14; retain under the existing 90-day Ticket AI policy.
- Agent primary-team changes are blocked until every assigned ticket is reassigned to an eligible Agent in its current team or has only its Agent assignment cleared while preserving its team assignment. Only the Tenant Admin or Manager of that currently assigned team may perform the disposition; validate and audit it server-side.
- When a Customer has no related tickets, the configurable 365-day retention period starts at Customer.CreatedAt. A newly associated ticket suspends pending cleanup eligibility; no Customer is purged while any related ticket is active; after all related tickets are terminal (Closed or Cancelled), the 365-day period restarts from the latest terminal-transition timestamp. Revalidate relationships and eligibility immediately before deletion.

- Tool calls are allowlisted, authorized, bounded by timeout, and represented in an audit record. 

- CI runs build and automated tests on pull requests; failures block the normal merge path. 

- Setup and deployment are documented, and secrets are absent from the repository. 

- A repeatable evaluation run records results and model/prompt identifiers. 
- Platform Admin can manage tenants, the predefined-role permission matrix, and global operational/retention settings; Tenant Admin user management is tenant-scoped.
- Privileged Platform Admin permission changes cannot take effect without approval by a second independent Platform Admin; self-approval and self-elevation are denied and audited.
- Unauthorized role/resource actions and cross-tenant access are denied through direct backend requests as well as the UI.
- Tenant Admins can manage users, teams, primary team managers, and Agent memberships only in their tenant; each Agent has exactly one primary team and Managers can belong to multiple teams.
- Authorized users can create and manage synthetic tickets through the tenant/team-scoped workflow; creation enforces the required fields, New status, and role-derived assignments in sections 5.10 and 6.5; resolution requires a non-empty summary of 20 to 2,000 characters, closure is only from Resolved and requires valid resolution notes of 1 to 2,000 characters, cancellation has mandatory reason/notes and is terminal, and cancellation is not counted as successful resolution/closure.
- Ticket creation validates customer/tenant scope and all required business fields; Support Agents and Support Managers may select only Customers already associated with a different ticket currently in the creator's authorized scope, and the new ticket does not establish or expand Customer access. Agent tickets are system-assigned to the creating Agent and current primary team, Tenant Admin tickets start unassigned, Manager tickets are assigned within a currently assigned team, and routine Platform Admin ticket creation is not authorized by the first-release role model; invalid or unauthorized assignment inputs are denied and audited.
- Escalation allows Agent requests only with a non-empty reason, permits execution only by an authorized assigned-team Manager or tenant-scoped Tenant Admin, limits targets to eligible predefined queues/teams within the actor scope, requires a separate non-empty execution reason, preserves status and assignment history, and does not automatically change Priority; unauthorized attempts are denied and audited.
- Managers cannot access other teams' or completely unassigned tickets; Agents cannot assign/reassign tickets; the existing Tenant Admin role owns central triage and can view/manage/route tickets that have neither team nor Agent assignment only within that Admin's tenant. Platform Admin has no routine tenant ticket-business access.
- First-release categories and priorities are fixed; only category-to-default-queue recommendations among the predefined queues may change, through versioned change plus independent second-Platform-Admin approval. Existing ticket values/assignments are not automatically changed; tenant and support roles cannot modify global configuration.
- Operational settings and conversation-context limits are validated, centralized, versioned, and auditable; the context maximum defaults to 10 complete turns with a technical safe upper bound, and changing it does not modify stored history. The initial values are in section 5.11.
- Deleted knowledge is unavailable to retrieval immediately and is physically purged from primary storage/indexes within 30 days; backups expire within 30 days and deletion records are reapplied after restoration.
- Tenant deactivation blocks access and retrieval without deleting retained data. The 30-day grace period starts only when pending-deletion/deactivation and access revocation are complete. During the grace period and before purge, the affected Tenant Admin may request reversal through the dedicated support channel using pre-deactivation identity/contact verification and an additional independent check. Two distinct independent Platform Admins must approve, neither the requester nor original deletion reviewer. Keep all tenant access revoked until both approvals and completed reversal; reject reversal after grace expiry or purge start.
- After the full 30-day grace period and independent second Platform Admin approval, permanent tenant deletion overrides the 365-day deactivated-user retention period and purges eligible personal and business records; retain only the exhaustive irreversibly pseudonymized allowlist in section 5.11 under existing audit controls, exclude all other fields and deleted content, and permanently purge retained metadata by the existing 365-day audit-retention expiry.
- Closed and Cancelled tickets use the configurable 365-day retention period; application logs are retained 30 days, and feedback, Ticket AI results, conversations, and evaluation data/results are retained 90 days as specified.
- Audit records include the applicable actor, tenant, action/outcome, timestamp, and correlation ID without unnecessary sensitive content.
- Password recovery uses ASP.NET Core Identity and a real configured email provider, generic reset responses, time-limited single-use tokens, safe delivery failures, and role-scoped administrative recovery.
- Deactivated user accounts cannot reset passwords until separately reactivated; this restriction does not disclose account status through a non-generic reset response.
- Long-running AI/RAG/ticket/knowledge operations persist a job, return HTTP 202 and a Job ID, and expose authorized status/results without rerunning work on poll.
- Predefined natural-language analytics use only the read-only functions and role scopes in sections 5.5 and FR-AN-06; advanced analytics and arbitrary text-to-SQL remain out of scope.
- Support Agents can edit only Subject and Description on authorized tickets and cannot assign/reassign or directly change Category/Priority. Direct Category/Priority changes follow FR-TM-14; correction requests are separately persisted and decided by authorized Managers or Tenant Admins.
- Category/Priority correction requests retain the existing ticket value while pending, enforce role/team/tenant and eligible-state rules, reject duplicate active requests for the same ticket/field, and audit request and decision data.
- Ticket cancellation requests are separately persisted; pending requests do not change authoritative ticket fields. Only authorized Tenant Admins or assigned-team Support Managers can approve/reject; approval cancels only eligible tickets, rejection preserves the ticket, and history is audited.
- Authorized actors can cancel Queued or Processing background jobs under section 5.14; queued cancellation prevents execution, processing cancellation stops at a safe checkpoint, partial results are not exposed, and concurrent completion preserves a committed Completed state.
- Only the password, ticket, knowledge, account, and Platform Admin permission-change email events explicitly listed in section 5.15 are sent; recipient authorization, deduplication, privacy, audit, and safe delivery-failure behavior are enforced.
- Proposed evaluation percentages remain non-gating; runs report defined numerators, denominators, model/prompt versions, limitations, and failures.

- Support Agents can be assigned only to tickets in their single current primary team, with no cross-team exception or separate grant; Tenant Admins may route across their tenant but may assign an Agent only when that Agent belongs to the ticket's assigned team. Managers may assign/reassign only within their assigned teams. Server-side tenant/team validation is required for every assignment and reassignment; unauthorized assignments are denied and audited. Primary-team changes use the authorized Tenant Admin workflow, immediately revoke out-of-scope Agent access, and validate/audit any resulting ticket assignment changes.
- The complete direct status transition matrix is enforced: Tenant Admin may perform only New→Open, Resolved→Closed, Resolved→Open, and Closed→Open in their tenant; Agents and assigned-team Managers may perform only their enumerated transitions; all other direct transitions are denied. Cancellation remains a separate request/approval workflow and is allowed only as explicitly defined in section 6.11. Every direct transition revalidates current authorization and is audited. New→Open is permitted only for a currently assigned and authorized Support Agent, a Support Manager for a ticket in an assigned team (including a team-queued ticket without an individual Agent), or a Tenant Admin for any ticket in their own tenant including completely unassigned tickets. Platform Admin and ticket creation alone do not grant this permission.

- AI urgency uses Critical, High, Medium, and Low as values distinct from Ticket.Priority; SuggestedUrgency remains unchanged, acceptance/override updates only ReviewedUrgency and reviewer/time metadata, current role/tenant/team/ticket/assignment scopes are enforced, Platform Admin has no individual-result access, urgency review never changes Ticket.Priority, any Priority change follows FR-TM-14, and the existing 90-day Ticket AI retention applies.
- Feedback `reason` is optional, canonical, trimmed, and validated to 1 to 1,000 Unicode code points when supplied; empty/whitespace-only values are rejected, any illustrative `Comment` maps to it, existing access/retention rules apply, and its content is never copied into audit logs; corresponding tests pass.
- After tenant deletion, retain exactly the allowlist in the Deleted-tenant audit boundary: audit event ID; irreversibly pseudonymized actor, independent approver (where applicable), and tenant-reference identifiers; action/event type; resource type and non-business audit reference limited to tenant deletion/privileged approval; necessary structured permission values; UTC request/approval/execution timestamps; outcome/status; and correlation ID. Exclude all other fields, free text, business/customer identifiers or content, personal data, and secrets; protect the retained metadata and permanently purge it by the existing 365-day audit-retention expiry.
- A primary-team change is blocked until every Agent-assigned ticket is reassigned to an eligible Agent in its current team or has only its Agent assignment cleared while preserving its team assignment; only the Tenant Admin or Manager of that assigned team may perform the disposition.

**14. Test Strategy** ****

| **Test level**  | **Coverage examples**  |
| --- | --- |
| Unit  | Chunking, 20 MB file validation, tenant/team filter construction, default-deny permission mapping including Feedback/Read, independent approval checks, ticket creation required-field validation, existing-scope Customer eligibility, and role-derived initial assignment, escalation permission/target/reason validation, deletion-reversal identity/access/approval rules, including pre-deactivation contact designation, separate-channel confirmation, verifier independence, and pending behavior, retention/configuration validation including Customer.CreatedAt and ticket-terminal timer resets, Customer/Ticket Search matching and filters (AND across fields, OR within multi-select), date boundaries, sorting, page-size validation, ticket field permissions and complete transition permissions/denials, fixed taxonomy and approved queue mapping, feedback-reason Unicode code-point limits, including supplementary-plane boundary cases, context limits, DTO validation, output parsing, and queued/processing job cancellation including state races.  |
| Integration  | SQL repositories; role-specific ticket creation, existing-scope Customer eligibility, and assignment persistence; escalation request/execution, reason and target history; Customer/Ticket Search with filtering before pagination and total-count metadata; ticket correction/cancellation persistence; Feedback Read scopes and Unicode code-point reason validation; Customer email masking/unmask audit; ticket configuration versioning and independent approval; Blob/Search operations; persisted jobs/cancellation; tenant deletion and reversal support-channel, one-time challenge, designated-contact confirmation, authorized verifier independence, approval, access-restoration and retention behavior; analytics date windows; email provider behavior; configuration and audit history.  |
| API  | Identity recovery, tenant/user/team administration, two-person privilege safeguards, ticket-create required fields/status/role-derived assignments and existing-scope Customer eligibility, escalation authority/targets/reasons, deletion-reversal channel and both verification steps with verifier independence, Feedback Read and Unicode code-point reason validation, Customer/Ticket Search contracts and scopes, email masking, assistant roles, role-scoped analytics/date windows, complete ticket transition matrix and taxonomy configuration, cancellation/correction requests, job 202/status/result/cancel contracts, tenant/team isolation, and safe email/error handling.  |
| AI evaluation  | Recall@5, claim-level grounding, citation precision, abstention, structured output validity, prompt injection, and explicit numerator/denominator reporting.  |
| Security  | Default-deny authorization for ticket fields/transitions/configuration, ticket assignment spoofing and cross-team routing, escalation role/team/tenant boundaries, reversal-channel one-time challenge and designated-contact verification, authorized verifier independence, and continued access revocation, independent configuration/deletion approvals, job cancellation, role-scoped analytics and Customer/Feedback access, reassignment revocation, deletion/reversal boundaries, search enumeration, partial-result protection, email masking, sensitive-data minimization, and audit controls.  |
| End-to-end  | Tenant/user/team setup and authorization; approved knowledge retrieval; role-scoped analytics with deterministic date windows; Customer/Ticket Search matching, filters, sorting, pagination, and email masking; Feedback reason validation/read scopes; ticket creation as Agent, Tenant Admin, and Manager with expected initial assignment and existing-scope Customer eligibility; full ticket transitions and denied pairs; authorized escalation request/review/execution and denied targets; taxonomy configuration approvals; deletion/reversal through the independent support channel with pre-deactivation designation, separate-channel contact confirmation, authorized verifier separation, and no premature access restoration; conversation-context limits; job cancellation; account recovery/email.  |
| Operational  | Health, telemetry, audit, retention, tenant deactivation/deletion/reversal including support-channel availability, one-time challenge and designated-contact verification, authorized verifier independence, approval independence, grace-period timing, and continued access revocation until completed reversal; analytics window boundaries, search pagination, configuration changes, context limits, feedback validation, email delivery, cleanup/retries/timeouts, and deployment smoke test.  |
 

**Ticket creation and escalation verification:** Test required and rejected fields, Customer tenant/scope checks, New initial status, system-generated fields, Agent primary-team/self assignment and missing-primary-team rejection, Tenant Admin unassigned default and tenant-only triage, Manager assigned-team creation and optional eligible Agent, denial of routine Platform Admin ticket creation, and assignment spoofing denial/audit. Test each escalation requester/executor role and allowed/denied ticket scope, predefined target constraints, non-empty request/execution reasons, no self-approval, status preservation, no automatic Priority change, routing history, authorization revalidation, and audit outcomes.

**Transition-matrix verification:** Test every enumerated direct source/target/role combination and denied transition, including Tenant Admin's only permitted direct transitions, all New→Open conditions, creator-only denial, Platform Admin denial, current-authorization/status revalidation, and successful transition history/audit. Separately test that authorized cancellation approvals remain available only through the cancellation request workflow.

Required assignment and status-transition coverage must test successful and denied role/scope combinations, including cross-team Agent assignment denial, Tenant Admin routing with Agent/team validation, primary-team change and immediate access revocation, unauthorized assignment audit, all specified New → Open role conditions, creator-only denial, Platform Admin denial, current-authorization/status revalidation, and successful transition history/audit.

**Tenant deletion/reversal verification:** Confirm the grace period starts only after deactivation and access revocation; before deactivation, the Tenant Admin designates and confirms a separate active tenant user of any role and records the structured setting fields from section 5.11; the independent support channel remains available without tenant login; requester identity is checked against pre-deactivation records using the requester's one-time challenge and the designated contact's separate-channel confirmation; no identity documents are required; the authorized Support Operations verifier is distinct from the requester, contact, original deletion reviewer, and both reversal approvers and cannot approve, execute, or restore access; if the contact is unavailable or cannot confirm, the request stays pending and access revoked; no normal tenant access is restored for request submission; two distinct independent Platform Admins approve, neither the requester nor original deletion reviewer; access remains revoked until both approvals and completed reversal; reversal is unavailable after expiry or purge start; pending requests do not start purge; and verification outcome/timestamp, review, approval, transition, actor, outcome, and execution status are audited subject after deletion to the existing allowlist and pseudonymization rules.

Also test that tenant deletion retains exactly the allowlisted audit event/actor/approver/tenant/action/resource/permission/timestamp/outcome/correlation fields under the required pseudonymization and access controls, excludes every other field/content, and permanently purges by the existing 365-day expiry; Feedback `reason` remains canonical and is never copied to audit; urgency suggestions validate against Critical, High, Medium, and Low while remaining a business attribute separate from Ticket.Priority, preserve SuggestedUrgency through authorized acceptance/override, set only ReviewedUrgency with reviewer/time metadata, deny Platform Admin individual-result access, enforce Support Agent/current-assignment, Support Manager/assigned-team, and Tenant Admin/tenant scopes on every read/review, and never modify Ticket.Priority through urgency review; and primary-team changes are blocked until every affected ticket is validly reassigned within its current team or has only its Agent assignment cleared, with unauthorized dispositions denied and audited.

Unit, API, security, and end-to-end tests must cover the Critical/High/Medium/Low urgency value set; the distinct SuggestedUrgency and ReviewedUrgency fields; acceptance and override behavior; preservation of SuggestedUrgency and reviewer/time metadata; permitted Support Agent, assigned-team Support Manager, and tenant-scoped Tenant Admin access; Platform Admin denial; current-authorization revalidation; 90-day retention; and the invariant that urgency review never changes Ticket.Priority. Any Priority change remains governed and tested under FR-TM-14.

**15. GitHub and Copilot Delivery Workflow** ****

1. Create a GitHub issue for each bounded task with acceptance criteria and test expectations.
2. Ask Copilot in VS Code to analyze the issue and propose a plan; review it before implementation.
3. Implement small, reviewable changes; the developer owns architecture and security decisions.
4. Use Copilot to draft tests, then inspect and add negative/security cases.
5. Run formatting, build, unit/integration tests, and relevant AI evaluation locally.
6. Open a PR linked to the issue with design notes, test evidence, and migration/configuration details.
7. Use CI as a quality gate; require human review and never blindly merge AI-generated code.
8. Maintain repository instructions covering conventions, security, test commands, and AI-code boundaries.

**16. Suggested 30-Day Delivery Boundary** ****

The mandatory release is the scope in section 4.1. Organize it as small, independently implementable and testable feature modules or vertical slices:

1. Identity and Access Management.
2. Support Team Management.
3. Administrative Configuration and Tenant Lifecycle.
4. Knowledge Management and Version Approval.
5. Ticket Management and Cancellation.
6. Persisted Asynchronous Jobs.
7. Transactional Email and Account Recovery.
8. AI Ticket Intelligence.
9. AI Customer Assistant.
10. Agent Copilot.
11. Analytics and Reporting.
12. Audit and Monitoring.
13. Evaluation and Quality Assurance.
14. Customer Search and Feedback Access.

For each module, define acceptance criteria, dependencies, and integration contracts; include relevant unit/API/integration/security tests; verify role, tenant, team, and approval controls; and maintain required documentation/audit coverage. Decide implementation order, task breakdown, dependency sequencing, resource allocation, and milestones separately during Implementation Planning based on technical dependencies and available capacity.
 

This is an intensive learning build, not a commitment to production readiness. Prioritize a thin, working vertical slice over optional features. 

**17. Risks, Assumptions, and Open Questions** ****

| **Type**  | **Item**  | **Handling / decision**  |
| --- | --- | --- |
| Assumption  | CloudDesk is fictional; all demo data is synthetic.  | Keep sample content marked fictional.  |
| Assumption  | Azure AI model and search resources are available.  | Confirm region, model availability, quotas, and cost.  |
| Risk  | Model output may be inaccurate or overconfident.  | Ground, abstain, cite, evaluate, and require human review.  |
| Risk  | Cross-tenant leakage through filters or caching.  | Centralize tenant scoping; add negative integration tests.  |
| Risk  | Parsing/indexing can fail on complex files.  | Limit formats/size; expose status; add retries and safe errors.  |
| Risk  | Cloud costs may exceed the learning budget.  | Use small datasets, caps, alerts, and teardown instructions.  |
| Open question  | Which exact Azure AI generation and embedding model deployments and region will be used?  | Resource selection and provisioning remain deferred. The mandatory implementation is a secure configurable integration with Platform Admin management, validation, activation, rollback, Key Vault secrets, and Managed Identity preference.  |
| Open question  | What are the exact model-specific token limits and monthly monetary cost budget?  | Decision remains deferred until model/provider selection and subscription pricing are validated. Mandatory controls include model-wise/per-operation limits, daily/monthly budgets, thresholds, alerts, throttling/blocking, usage/cost reporting, and server-side enforcement.  |
| Open question  | Which email provider, sender identity, and deployment configuration will be selected?  | Provider/sender selection remains deferred. Azure Communication Services Email and SendGrid are supported initial options; provider-independent configuration, secure secrets, environment allowlists, status, and retry controls are mandatory.  |
| Open question  | What bounded background timeout and retry settings are appropriate for each operation/provider?  | Initial proposed defaults and bounded retry policy are specified in section 5.11/5.14. Final values remain configurable and may be adjusted only within enforced hard limits after provider validation and load/performance testing.  |
| Proposed evaluation target  | Recall@5 >= 80%, Grounded Answer Rate >= 90%, Citation Precision >= 95%, and 100% on the initial no-answer/structured-output/prompt-injection cases.  | These are measurement targets only, not release gates, and remain non-gating after Human Requirement Approval unless separately changed by an explicit human decision. Tenant, team, and role authorization denial remains mandatory.  |
 

**18. Definition of Done** ****

- The first-release Platform Admin role has no direct individual Customer-record access or exceptional Customer investigation; authorized single-tenant aggregate analytics and independently approved privileged operations remain within their defined scopes.
- AI urgency uses Critical, High, Medium, and Low as values distinct from Ticket.Priority; SuggestedUrgency remains unchanged, acceptance/override updates only ReviewedUrgency and reviewer/time metadata, current role/tenant/team/ticket/assignment scopes are enforced, Platform Admin has no individual-result access, urgency review never changes Ticket.Priority, any Priority change follows FR-TM-14, and the existing 90-day Ticket AI retention applies; corresponding tests pass.
- Feedback `reason` is optional, canonical, trimmed, and validated to 1 to 1,000 Unicode code points when supplied; empty/whitespace-only values are rejected, any illustrative `Comment` maps to it, existing access/retention rules apply, and its content is never copied into audit logs; corresponding tests pass.
- Tenant deletion and reversal enforce pre-deactivation designation of a separate active tenant contact, one-time challenge plus separate-channel contact confirmation, an explicitly authorized and independent Support Operations verifier, no identity documents, pending-and-access-revoked behavior when contact verification fails or is unavailable, two distinct independent approvers excluding the requester and original deletion reviewer, and no restoration before completed approval. After deletion retain only the existing irreversibly pseudonymized audit allowlist and no contact/designation data or verification fields outside it; permanently purge the allowlist by the existing 365-day audit-retention expiry; corresponding tests pass.
- Agent primary-team changes are blocked until all affected ticket assignments are validly dispositioned by the Tenant Admin or Manager of each ticket's current team; reassignment remains within that team or clears only the Agent assignment, preserving the team assignment; corresponding tests pass.

- Requirement is implemented or explicitly deferred. 

- Acceptance criteria are met and relevant tests are committed. 

- Tenant, team, role, resource/action, Customer Read/Search, and Feedback Read scope checks are applied and tested for affected data paths; privileged Platform Admin changes enforce independent approval.
- Tenant/user/team administration, version-specific knowledge approval, ticket lifecycle/cancellation, async job access, account recovery/email, and relevant audit events are covered by tests.
- AI Customer Assistant access is limited to the four internal roles; external customers are denied. Dashboard and predefined analytics enforce FR-AN-06, and deactivated accounts cannot reset passwords until separately reactivated.
- Agent ticket field restrictions, Category/Priority correction requests, ticket-cancellation requests, and explicitly approved email event/recipient rules are covered by their relevant automated tests.
- Background-job cancellation is covered by unit, integration, API, security, and end-to-end tests, including authorization, queued and processing cancellation, safe checkpoints, concurrent completion, idempotency, and prevention of partial-result exposure.
- Ticket Search and Customer Search use the specified fields, match/filter logic, date boundaries, sorting, page defaults/maximum, filter-before-pagination behavior, total count, and metadata; role scope is enforced server-side for search and direct IDs.
- Feedback Read enforces the defined role scopes, returns only the permitted feedback fields, does not expose conversation history/message content, and is audited.
- Customer email is masked for Platform Admin, Support Manager, and Support Agent across API, search, AI tools, and lookup; only Tenant Admin may unmask through an explicitly authorized own-tenant Customer-detail operation, with every full-email access audited.
- Tenant Admin central triage, assigned-team Manager access, single-primary-team Agent assignment with no exception, immediate Agent access revocation after assignment/team/scope loss, the complete explicit direct status transition matrix (including only the four listed Tenant Admin transitions and denial of every other direct pair), the separate authorized cancellation request/approval workflow, server-side validation, denial/audit behavior, and Platform Admin's lack of routine tenant ticket-business access are enforced and tested.
- Ticket creation enforces the five required business fields, New initial status, system-managed identifiers/tenant/timestamps, and role-specific initial assignment; unauthorized creation or assignment is denied and audited. Escalation enforces Agent request-only, assigned-team Manager and tenant-scoped Tenant Admin execution, predefined targets, separate mandatory reasons, status/priority invariants, history, and audit.
- Tenant deletion reversal remains available through the independent support channel after tenant access revocation; pre-deactivation contact designation, requester one-time challenge, separate-channel contact confirmation, authorized verifier independence, pending behavior on failed/unavailable contact, two independent approvals, no premature access restoration, and rejection after purge begins are enforced and tested under the deleted-tenant audit boundary.
- Configured request/rate/concurrency/time/upload limits and the audited Platform Admin-configurable context maximum (default 10 complete turns with a technical safe upper bound), independent model/job timeouts, Customer no-ticket retention from Customer.CreatedAt, retention timer resets after all related tickets become terminal, revalidation before deletion, tenant deactivation/deletion/reversal, and cleanup behaviors are validated.
- Approved tenant deletion after the 30-day grace period and independent second Platform Admin approval overrides the 365-day deactivated-user retention period; only minimum necessary protected audit metadata remains under the existing independent policy/access controls and cannot restore tenant/business records.
- Real email delivery and safe failure/retry behavior are validated in controlled test environments without exposing secrets or reset tokens.

- Analytics dashboards and predefined natural-language queries use identical calendar 7/30-day Asia/Kolkata windows, inclusive-start/exclusive-next-day-end boundaries, UTC querying, and explicit range/timezone/scope metadata; corresponding tests pass.
- First-release ticket categories and priorities remain fixed; only predefined category-to-queue recommendations may change through a versioned independent second-Platform-Admin approval flow, without changing existing tickets or assignments; corresponding tests pass.
- The configurable conversation context uses the most recent complete turns, defaults to 10, enforces a technical safe upper bound, and changing the limit does not alter history; corresponding tests pass.

- Errors, loading, and empty states are handled. 

- Telemetry is useful without exposing secrets or unnecessary customer content. 

- Documentation covers setup, configuration, tests, deployment, and known limitations. 

- PR is linked to an issue and passes CI and human review. 

**Appendix A. Recommended Initial Backlog** ****

| **Epic**  | **Example issues**  |
| --- | --- |
| Foundation  | Configure React/.NET and local Identity recovery; define tenants/users/default-deny RBAC and two-person privileged approval; add admin console, operational settings, and CI.  |
| Support teams  | Tenant-scoped team CRUD and membership; primary Manager and Agent team rules; audit and access tests.  |
| Ticket management  | Deterministic synthetic seed data; explicit ticket transitions/cancellation; tracked Category/Priority correction and cancellation requests; team assignment; role permissions; audit/activity; categories and queues.  |
| Knowledge  | Upload API; 20 MB validation; version-specific approval; retention/deletion controls; extraction; chunking; embeddings; approval-aware index lifecycle and status UI.  |
| Async jobs and email  | Persisted job APIs/workers; 202/status/result/cancellation; bounded retries/timeouts; real provider abstraction; password recovery/change confirmation and approved notifications with safe delivery.  |
| Assistant  | Chat API; retrieval; prompt versioning; citation DTO; abstention; conversation UI; feedback submission and scoped Feedback Read.  |
| Customer access  | Role-scoped Customer Search, lookup/detail, email masking and authorized unmask audit; customer retention and tenant-deletion coverage.  |
| Ticket copilot  | Ticket summary/classification schema; reply draft; human edit flow; read-only lookup tools.  |
| Quality & operations  | Tenant/team/RBAC/approval tests; non-gating evaluation runner; prompt-injection tests; audit/telemetry; configurable limits; retention and deletion; deployment; demo runbook.  |
 

**Appendix B. Glossary** ****

| **Term**  | **Meaning**  |
| --- | --- |
| RAG  | Retrieval-augmented generation: retrieve relevant content and provide it to a model as evidence.  |
| Embedding  | Numerical representation of text used for semantic similarity search.  |
| Chunk  | A segment of a source document indexed and retrieved independently.  |
| Grounded answer  | A response supported by available evidence, ideally with traceable citations.  |
| Abstention  | Declining to provide a substantive answer when evidence is insufficient.  |
| Tenant isolation  | Controls preventing one organization from accessing another organization's data.  |
| Support team  | Tenant-owned group with assigned Support Manager and Agents; controls the team scope for ticket visibility and actions.  |
| Approved knowledge version  | Exact processed document version approved by a Tenant Admin and eligible for authorized retrieval until changed, reprocessed, rejected, or deleted.  |
| Background job  | Persisted, tenant-scoped record of a long-running operation with authorized status/result access.  |
| Category/Priority correction request  | A persisted Agent request to change a ticket's Category or Priority, decided by an authorized Manager or Tenant Admin without changing the ticket while pending.  |
| Ticket cancellation request  | A persisted Agent request for an authorized Tenant Admin or assigned-team Support Manager to cancel an eligible ticket.  |
| Background job cancellation  | An authorized request to stop a queued or processing job without exposing partial results or overwriting a completion already committed.  |
| Cancelled ticket  | Terminal ticket outcome distinct from resolution or closure; retained, not physically deleted, and excluded from successful resolution/closure metrics.  |
| Customer Search  | Server-side, role-scoped Customer search with defined match fields, filters, sorting, pagination, and email masking.  |
| Feedback Read  | Permission-scoped access to limited feedback metadata that does not grant conversation-history or message-content access.  |
| Central triage  | The existing Tenant Admin's within-tenant authority to view, manage, and route tickets with neither team nor Agent assignment.  |
| Human-in-the-loop  | A workflow where a person reviews or approves AI-generated content or actions.  |
 
