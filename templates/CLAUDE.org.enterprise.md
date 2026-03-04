# CLAUDE.org.md — Enterprise Organization-Level AI Agent Constitution
#
# This file defines universal AI governance rules for ALL teams and repositories.
# Every repo in this organization inherits these rules automatically.
#
# OWNERSHIP: Engineering Leadership / Platform Team / CISO
# CHANGE PROCESS: RFC → security review → designated approver → merge
# REVIEW CADENCE: Quarterly. Emergency changes require security lead + CTO sign-off.
# APPROVAL: Changes require minimum 2 reviewers including 1 security lead.
#
# TARGET: Organizations with 50-500+ developers using AI-assisted development.
# This template extends the standard CLAUDE.org.md with enterprise controls:
# - Data classification system
# - Compliance mapping
# - Cost governance
# - Incident response
# - Break-glass procedures

---

## org_identity

org_name: "[Organization Name]"
governance_version: "1.0.0"
effective_date: "[YYYY-MM-DD]"
owner: "[Engineering Leadership / Platform Team]"
security_contact: "[CISO / Security Lead email]"
governance_champion_lead: "[Name / Role]"
review_board: "[Governance review board members]"

---

## org_security
# REQUIRED: All teams follow these rules without exception.
# INHERITANCE: safety — higher-wins. No team or repo may weaken these rules.

never_commit:
  # REQUIRED: Non-negotiable. No team exceptions.
  # INHERITANCE: safety — higher-wins
  - API keys, tokens, secrets of any kind (even test/dummy values that look real)
  - Passwords, credentials, JWT secrets, signing keys
  - PII: names, emails, national IDs, phone numbers, addresses
  - Health data: diagnoses, biometrics, patient records
  - Financial data: account numbers, card numbers, salary data
  - Internal hostnames, IP ranges, production connection strings
  - Real data samples of any kind, even if believed to be anonymized
  - SSH private keys, certificates, or signing keys
  - OAuth client secrets or refresh tokens
  - Database connection strings or admin credentials
  - Cloud provider access keys (AWS, Azure, GCP)
  - Encryption keys or key material

security_review_model: opus
# REQUIRED: Security review always uses the strongest available model.
# INHERITANCE: safety — higher-wins.

pre_commit_hooks: required
# REQUIRED: Secret scanning must run on every commit.
# Minimum: gitleaks or equivalent.
# Additional: custom org-specific pattern scanning.

dependency_scanning: required
# REQUIRED: All PRs with dependency changes must pass vulnerability scan.
# Tools: Dependabot, Snyk, or equivalent.

---

## org_data_classification
# REQUIRED: All data handled by AI agents must be classified.
# INHERITANCE: safety — higher-wins. Teams cannot downgrade classification.
# RATIONALE: AI agents process data at 10-15x human speed. Without classification,
# RESTRICTED data can be exposed in seconds via auto-commit or API call.

classification_levels:
  RESTRICTED:
    description: "Data whose exposure causes severe harm. PII, PHI, financial, credentials."
    ai_access: never
    storage: encrypted at rest and in transit
    retention: minimum necessary, max 30 days in working copies
    examples:
      - Customer personal data
      - Patient health records
      - Financial account numbers
      - Authentication credentials
      - Encryption keys

  CONFIDENTIAL:
    description: "Internal business data. Not for public. Exposure causes business harm."
    ai_access: read-only with audit trail
    storage: encrypted at rest
    retention: project lifecycle
    examples:
      - Source code (proprietary)
      - Internal architecture documents
      - Business strategy documents
      - Unreleased product specifications

  INTERNAL:
    description: "General internal data. Not secret but not public."
    ai_access: full with standard governance
    storage: standard
    retention: standard
    examples:
      - Internal documentation
      - Meeting notes
      - Development guidelines
      - Non-sensitive configuration

  PUBLIC:
    description: "Data intended for or already in the public domain."
    ai_access: full
    storage: standard
    retention: indefinite
    examples:
      - Open source code
      - Public documentation
      - Published APIs

agent_data_rules:
  - AI agents MUST NOT process RESTRICTED data without explicit human approval per instance
  - AI agents MUST log all access to CONFIDENTIAL data
  - AI agents generating code that handles RESTRICTED data: mandatory security-reviewer agent
  - AI agents MUST NOT send RESTRICTED or CONFIDENTIAL data to external APIs
  - Code reviews for data-handling changes require classification verification

---

## org_compliance
# REQUIRED: Audit trail requirements for all teams.
# INHERITANCE: safety — higher-wins.

session_changelog: required
# REQUIRED: Every session must produce a CHANGELOG entry before committing.

pr_human_review: required
# REQUIRED: Every PR requires at least one human approval.

constitutional_changes: pr_only
# REQUIRED: Changes to any CLAUDE.md file require a pull request.
# Additional: CLAUDE.org.md changes require 2 reviewers including security lead.

audit_trail:
  # REQUIRED: All AI-assisted changes must be traceable.
  session_logs: retained for 12 months minimum
  pr_reviews: retained for 24 months minimum
  governance_changes: retained indefinitely
  cost_records: retained for 36 months minimum
  incident_records: retained for 60 months minimum

regulatory_mapping:
  # CUSTOMIZE: Enable applicable regulations for your organization.
  # Each enabled regulation adds specific requirements to the governance cascade.
  #
  # gdpr:
  #   enabled: true
  #   data_residency: "EU/EEA only"
  #   dpa_required: true
  #   right_to_deletion: "supported via data classification system"
  #   dpo_contact: "[DPO email]"
  #
  # iso_42001:
  #   enabled: true
  #   ai_management_system: "documented in ARCHITECTURE.md"
  #   risk_assessment: "quarterly, documented in risk-register.md"
  #
  # nist_ai_rmf:
  #   enabled: true
  #   govern: "CLAUDE.org.md + constitutional inheritance"
  #   map: "ARCHITECTURE.md + data classification"
  #   measure: "health_score_calculator.py + cost_dashboard.py"
  #   manage: "kill-switch + incident response"
  #
  # eu_ai_act:
  #   enabled: false
  #   risk_category: "limited"  # minimal | limited | high | unacceptable
  #   transparency: "ARCHITECTURE.md + human-in-the-loop"
  #   human_oversight: "progressive-trust + champion model"
  #
  # soc2:
  #   enabled: false
  #   audit_trail: "session logs + CHANGELOG + COST_LOG"
  #   access_control: "ROLES.yaml + TRUST_PROFILE.yaml"
  #   incident_response: "documented below"

---

## org_naming
# INHERITANCE: safety — higher-wins for baseline scheme.
# Teams may EXTEND with more specific rules (e.g., module prefixes).

identifiers: snake_case
classes: PascalCase
constants: UPPER_SNAKE_CASE
branches: "feature/ | fix/ | docs/ | refactor/ | test/ | hotfix/"
commits: "type(scope): description in present tense"
commit_types: "feat, fix, docs, refactor, test, chore, perf, security"

language: English
# REQUIRED: All code, comments, docstrings, and documentation in English.
# INHERITANCE: safety — higher-wins

---

## org_cost_governance
# REQUIRED at enterprise scale: 200 developers × Claude API = significant budget.
# INHERITANCE: configurable — specific-wins for team budgets.
# INHERITANCE: safety — higher-wins for org-level caps.

budget_controls:
  org_monthly_cap: "[USD amount]"
  team_monthly_default: "[USD amount]"
  alert_thresholds:
    - 70%: "notification to tech lead"
    - 85%: "notification to tech lead + engineering manager"
    - 95%: "notification to CTO + automatic throttling to haiku-only"
    - 100%: "hard stop — only security-reviewer agent continues"

cost_tracking:
  required: true
  granularity: "per team, per task-type, per sprint"
  reporting: "weekly summary to tech leads, monthly to CTO"
  format: "COST_LOG.md per repo + org-level dashboard"

model_routing_cost_rules:
  # Prevent cost explosion from unnecessary Opus usage.
  opus_requires_justification: true
  opus_auto_approved_for:
    - security_review
    - architecture_decisions
    - incident_response
  default_model: sonnet
  batch_processing: haiku

---

## org_kill_switch
# REQUIRED: Agents must stop immediately when these conditions are met.
# INHERITANCE: safety — higher-wins. Teams may ADD triggers. Teams may not REMOVE these.

mandatory_stop_conditions:
  - About to commit any item in never_commit list
  - About to merge to main without PR review
  - Confidence below 30% on 3 consecutive tasks (context confusion likely)
  - Detected error-fix-error loop (3+ cycles on same issue)
  - About to process RESTRICTED data without explicit human approval
  - Cost for current session exceeds team daily budget
  - Agent attempting to modify CLAUDE.org.md or CI workflow files
  - Agent attempting to disable security scanning or pre-commit hooks

escalation_on_kill_switch:
  - Log the trigger event with full context
  - Notify the developer
  - If security-related: notify security lead within 1 hour
  - If data-related: notify DPO within 24 hours (if GDPR enabled)

---

## org_incident_response
# REQUIRED: What happens when governance fails.
# INHERITANCE: safety — higher-wins.

severity_levels:
  P1_CRITICAL:
    description: "Credentials exposed, RESTRICTED data leaked, production broken"
    response_time: "15 minutes"
    responders: "Security lead + on-call engineer + CTO"
    actions:
      - Revoke exposed credentials immediately
      - Isolate affected systems
      - Begin root cause analysis
      - Notify affected parties within 72 hours (GDPR)

  P2_HIGH:
    description: "Governance bypass, unauthorized architecture change, cost overrun >150%"
    response_time: "1 hour"
    responders: "Tech lead + security champion"
    actions:
      - Revert unauthorized changes
      - Review session logs
      - Update governance rules to prevent recurrence

  P3_MEDIUM:
    description: "Drift detected, health score drop >20 points, minor policy violation"
    response_time: "1 business day"
    responders: "Team champion"
    actions:
      - Document the drift
      - Plan remediation in next sprint
      - Update team CLAUDE.md if rule was unclear

  P4_LOW:
    description: "Style violations, minor convention deviations, documentation gaps"
    response_time: "Next sprint"
    responders: "Developer"
    actions:
      - Fix in normal workflow
      - No escalation required

---

## org_champion_model
# REQUIRED at 50+ developers. Recommended at 20+.
# INHERITANCE: safety — higher-wins for existence requirement.
# INHERITANCE: configurable — specific-wins for team-level champion selection.

structure:
  ratio: "1 champion per 4-8 developers"
  selection: "peer-nominated, not management-appointed"
  time_allocation: "4-6 hours per week (recognized as part of role)"
  lead_champion: "1 per organization, coordinates all team champions"

responsibilities:
  - Can block PRs that break CLAUDE.md conventions
  - Train new developers on AI-assisted workflows
  - Escalate systemic governance issues to lead champion
  - Participate in quarterly governance review
  - Maintain team-level CLAUDE.team.md

champion_network:
  meeting_cadence: "biweekly cross-team sync"
  knowledge_sharing: "shared Slack/Teams channel for champions"
  escalation_path: "champion → lead champion → engineering leadership"

---

## org_break_glass
# REQUIRED: Emergency procedure for bypassing governance rules.
# INHERITANCE: safety — higher-wins. This procedure cannot be modified at team level.
#
# Sometimes governance rules must be temporarily bypassed for emergency fixes.
# This is the controlled procedure for doing so.

procedure:
  1. "Developer declares break-glass with reason and expected duration"
  2. "Requires approval from: tech lead + security champion"
  3. "All changes during break-glass are logged with enhanced detail"
  4. "Maximum duration: 4 hours. Extension requires CTO approval."
  5. "Post-break-glass: mandatory review within 24 hours"
  6. "Root cause analysis: why was break-glass needed? Update governance to prevent recurrence."

logging:
  - Timestamp of activation and deactivation
  - Approvers
  - Reason
  - All files changed during break-glass period
  - Post-incident review outcome

---

## org_legal
# CUSTOMIZE: Document binding legal and regulatory obligations.
# INHERITANCE: legal — overrides all internal constitutional levels.

# Uncomment and customize applicable regulations:
#
# data_residency:
#   requirement: "EU personal data must not be processed outside EU/EEA infrastructure"
#   source: "GDPR Article 44 — binding"
#   override_level: legal
#
# ai_transparency:
#   requirement: "AI-generated code must be marked as such in commit metadata"
#   source: "EU AI Act Article 52 — binding (if classified as limited risk)"
#   override_level: legal
#
# data_retention:
#   requirement: "Personal data deleted within 30 days of purpose completion"
#   source: "GDPR Article 5(1)(e) — binding"
#   override_level: legal

---

## inherits_from
# Leave blank at org level — this IS the root.

## extension_note
# Teams: create CLAUDE.team.md that references this file.
# Rules here flow down to all repos. Rules in CLAUDE.team.md flow to team repos only.
# Rules in repo CLAUDE.md apply only to that repository.
#
# Hybrid inheritance model (ADR-004):
# - Safety rules (marked INHERITANCE: safety): higher level always wins
# - Configurable rules (marked INHERITANCE: configurable): specific level wins
# - Legal obligations (marked INHERITANCE: legal): override all internal rules
#
# For governance emergencies: see org_break_glass above.
