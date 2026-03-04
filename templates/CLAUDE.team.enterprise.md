# CLAUDE.team.md — Enterprise Team-Level AI Agent Constitution
#
# This file extends the organization constitution for a specific team.
# All repos in this team inherit these rules in addition to org rules.
#
# OWNERSHIP: Tech Lead
# CHANGE PROCESS: PR with team review (minimum 1 team member + 1 champion)
# REVIEW CADENCE: Monthly, as part of team retrospective.
#
# This file EXTENDS org rules. It cannot WEAKEN them.
# If you need an exception to an org rule, follow the break-glass procedure
# or submit a PR to CLAUDE.org.md.
#
# ENTERPRISE ADDITIONS over standard template:
# - Trust profiles with domain-specific levels
# - Team-specific cost budgets
# - Agent orchestration configuration
# - Data classification overrides
# - Champion configuration

---

## inherits_from
# REQUIRED: Reference the org-level constitution.
- org: https://github.com/[org]/[governance-repo]/CLAUDE.org.md
# For local/on-prem setups:
# - org: ~/.claude/CLAUDE.org.md

---

## team_context

team: "[team name]"
domain: "[what the team works on — one sentence]"
stack: "[primary languages, frameworks, platforms]"
owner: "[Tech Lead name or role]"
repos: "[list of repos or link to team's GitHub org]"
team_size: "[number of developers]"
champion: "[AI governance champion name]"
champion_backup: "[backup champion name]"

---

## team_trust_profile
# INHERITANCE: configurable — specific-wins for trust levels.
# INHERITANCE: safety — higher-wins for minimum trust floors (security always Level 1).
#
# Trust is per domain, not global. Earned through clean sessions, reset on failure.
# At enterprise scale, this prevents both rubber-stamping and review burnout.

trust_levels:
  code_generation:
    current_level: 2       # Level 0-4
    auto_approve: false    # true at Level 3+
    review_depth: focused  # light | focused | thorough
    promotion_criteria: "10 clean sessions with no rework"
    demotion_trigger: "1 security finding or 2 quality regressions"

  architecture:
    current_level: 1
    auto_approve: false    # Never auto-approve architecture at team level
    review_depth: thorough
    required_reviewer: "tech lead or senior engineer"
    promotion_criteria: "5 clean architecture sessions reviewed by tech lead"

  security:
    current_level: 1       # CANNOT exceed Level 1 — org safety rule
    auto_approve: false    # NEVER — org safety rule
    review_depth: thorough # ALWAYS — org safety rule
    required_reviewer: "security champion or security lead"

  documentation:
    current_level: 3
    auto_approve: true     # Docs can be auto-approved at Level 3+
    review_depth: light
    promotion_criteria: "5 clean doc sessions"

  testing:
    current_level: 2
    auto_approve: false
    review_depth: focused
    promotion_criteria: "8 clean test sessions with >80% coverage"

  config_and_infra:
    current_level: 1
    auto_approve: false
    review_depth: thorough
    required_reviewer: "tech lead or DevOps engineer"

trust_reset_rules:
  - "Security finding in any domain: ALL domains drop 1 level"
  - "Production incident traced to AI change: affected domain drops to Level 0"
  - "Break-glass usage: review all trust levels at post-incident review"

---

## team_model_routing
# INHERITANCE: configurable — specific-wins (except security_review: safety — higher-wins)

routing_table:
  # INHERITANCE: safety — higher-wins (cannot change):
  security_review: opus

  # INHERITANCE: configurable — team overrides org defaults:
  architecture_decisions: opus
  complex_debugging: opus
  code_review: sonnet
  code_generation: sonnet
  refactoring: sonnet
  documentation: sonnet
  sql_transforms: sonnet
  test_generation: sonnet
  config_edits: haiku
  file_reads: haiku
  status_reports: haiku

---

## team_agents
# CUSTOMIZE: Which specialized agents this team uses.
# Org-mandated agents are inherited automatically.

always_active:
  - security-reviewer     # Inherited org requirement — cannot remove
  # Add team-specific always-active agents:
  # - drift-detector-agent

on_pr:
  - code-reviewer
  - quality-gate-agent
  # Add team-specific PR agents:
  # - [domain]-reviewer

on_architecture_change:
  - master-agent
  # - documentation-writer

on_demand:
  # - research-agent
  # - onboarding-agent

agent_orchestration:
  # At 200 devs, master-agent coordinates multi-step tasks.
  master_agent_triggers:
    - "Tasks spanning more than 2 agents"
    - "Architecture changes requiring multiple reviews"
    - "Multi-step features with cross-repo dependencies"
  max_parallel_agents: 4
  agent_timeout_minutes: 30

---

## team_cost_budget
# INHERITANCE: configurable — specific-wins within org caps.
# Team cannot exceed org_monthly_cap / number_of_teams (fair share baseline).
# Team CAN request budget increase via tech lead → engineering manager.

monthly_budget: "[USD amount — defaults to org_monthly_cap / team_count]"
alert_thresholds:
  - 70%: "notification to tech lead"
  - 90%: "notification to tech lead + engineering manager"
  - 100%: "throttle to haiku-only, security-reviewer continues"

cost_optimization:
  - "Batch documentation tasks (haiku)"
  - "Use sonnet for standard code generation (not opus)"
  - "Reserve opus for architecture + security only"
  - "Review weekly cost reports in team standup"

---

## team_blast_radius
# INHERITANCE: safety — higher-wins for org-level limits.
# INHERITANCE: configurable — specific-wins for team-level limits (can be stricter, not looser).

session_limits:
  max_files_per_session: 15        # Org default: 15. Team can lower, not raise.
  max_lines_per_file_change: 200   # Org default: 200. Team can lower, not raise.
  forbidden_combinations:
    - "architecture + implementation in same session"
    - "security + feature work in same session"
    - "CI/CD + application code in same session"

critical_files:
  # Files that require explicit human permission before AI modification.
  # Org-level critical files are inherited automatically.
  team_critical:
    - "CLAUDE.md"
    - "CLAUDE.team.md"
    - ".github/workflows/*"
    - "requirements.txt"
    - "pyproject.toml"
    - "Dockerfile"
    - "docker-compose.yml"
    # Add team-specific critical files:
    # - "src/auth/*"
    # - "migrations/*"
    # - "infrastructure/*"

---

## team_data_classification_overrides
# INHERITANCE: safety — higher-wins. Can only RAISE classification, never lower.
# Use this to mark team-specific data as higher classification than org default.

overrides:
  # Example: team handles payment data — elevate to RESTRICTED.
  # payment_data:
  #   org_classification: CONFIDENTIAL
  #   team_classification: RESTRICTED
  #   reason: "PCI-DSS compliance requires RESTRICTED handling"
  #
  # Example: team handles clinical trial data.
  # trial_data:
  #   org_classification: CONFIDENTIAL
  #   team_classification: RESTRICTED
  #   reason: "GCP/ICH compliance for clinical data"

---

## team_workflow
# INHERITANCE: configurable — specific-wins for additions.
# INHERITANCE: safety — higher-wins for removals (cannot remove org-required steps).

session_protocol_extensions:
  on_session_start:
    - "Check PROJECT_PLAN.md for current sprint goal"
    - "Verify session scope is consistent with sprint priorities"
    - "Check trust profile — announce current trust level for planned work"
    - "Check cost budget — announce remaining budget for this sprint"
    # Add team-specific checks:
    # - "Check shared service status page before integration work"
    # - "Verify feature flags are in expected state"

  on_session_end:
    - "Update PROJECT_PLAN.md sprint status"
    - "Flag architectural decisions in CHANGELOG.md"
    - "Update COST_LOG.md with session token usage"
    - "If trust-relevant: note session outcome for trust profile review"
    # Add team-specific end-of-session steps:
    # - "Post session summary to team channel"
    # - "Update shared service documentation if API changed"

  on_pr_creation:
    - "Include data classification of changed files in PR description"
    - "Tag security champion if RESTRICTED data handlers changed"
    - "Include cost impact estimate for new features"

---

## team_naming
# INHERITANCE: safety — higher-wins for baseline scheme from org.
# INHERITANCE: configurable — specific-wins for extensions.

extensions:
  test_files: "test_[module].py — all test files use test_ prefix"
  # Add domain-specific naming rules:
  # api_endpoints: "/api/v1/kebab-case"
  # database_tables: "snake_case with domain prefix (e.g., auth_users)"
  # terraform_resources: "snake_case with service_env_ prefix"
  # feature_flags: "SCREAMING_SNAKE_CASE with TEAM_ prefix"

---

## team_security
# INHERITANCE: safety — higher-wins. Extends (never weakens) org security rules.

data_handling:
  - "Never include production data samples in test fixtures"
  - "All new tables or data models must be reviewed for PII before merge"
  - "Data classification label required in PR for data model changes"
  # Add domain-specific data handling rules:

credential_handling:
  - "Rotate any accidentally committed credentials within 1 hour"
  - "All secrets managed via [vault/secrets manager] — never environment variables in CI"
  # Add team-specific credential rules:

---

## team_quality
# INHERITANCE: configurable — specific-wins for raising thresholds.
# INHERITANCE: safety — higher-wins for minimums (cannot go below org floor).

test_coverage_minimum: 70     # Raise above org floor if needed
pr_review_required_from: "tech_lead_or_senior"
health_score_minimum: 50      # Team-level floor (org floor may be lower)

quality_gates:
  - "All PRs must pass security-reviewer agent"
  - "All PRs must pass quality-gate-agent with score > 60"
  - "Architecture changes require code-reviewer + manual review"
  # Add team-specific quality gates:

---

## team_onboarding
# RECOMMENDED: Standardize how new developers are onboarded to AI-assisted workflow.
# This reduces the time from "new developer" to "productive with AI" from weeks to days.

new_developer_checklist:
  - "Read CLAUDE.org.md — understand org-level rules"
  - "Read this CLAUDE.team.md — understand team-level rules"
  - "Set up pre-commit hooks (gitleaks + ruff)"
  - "Complete first PR with AI assist under champion supervision"
  - "Review 2 AI-assisted PRs from other team members"
  - "Complete trust Level 1 assessment (5 supervised sessions)"

champion_onboarding:
  - "Shadow existing champion for 1 week"
  - "Review governance framework documentation"
  - "Participate in champion network meeting"
  - "Handle first governance incident under supervision"

---

## extension_note
# Repos using this team constitution:
# 1. Inherit all org rules (from inherits_from above)
# 2. Inherit all team rules defined in this file
# 3. Add project-specific rules in their own CLAUDE.md
#
# Repo-level CLAUDE.md structure:
#
# ## inherits_from
# - org: [org URL]
# - team: [team URL or path to this file]
#
# ## local_rules
# [project-specific rules that extend team rules]
