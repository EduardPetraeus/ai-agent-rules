# Compliance Mapping

How ai-agent-rules maps to regulatory and industry standards.

---

## Standards Matrix

| Standard | Framework Element | Notes |
|---|---|---|
| **NIST AI RMF** | | |
| GOVERN | CLAUDE.org.md + constitutional inheritance | Organizational governance policies |
| MAP | ARCHITECTURE.md + data classification | System context and risk identification |
| MEASURE | health_score_calculator + cost_dashboard | Metrics and monitoring |
| MANAGE | Kill-switch + incident response | Risk response and recovery |
| **ISO 42001** | | |
| AI Management System | CLAUDE.org.md + session protocol | Documented management framework |
| Risk Assessment | Health score + drift detection | Continuous risk monitoring |
| Documentation | CHANGELOG + COST_LOG + DECISIONS.md | Audit trail and decision records |
| **EU AI Act** | | |
| Transparency | ARCHITECTURE.md + human-in-the-loop | System documentation and oversight |
| Human Oversight | Progressive trust + champion model | Graduated human control |
| Risk Management | Blast radius control + kill-switch | Proportionate risk mitigation |
| Technical Documentation | Templates + governance files | Complete system documentation |
| **GDPR** | | |
| Data Protection | Data classification in CLAUDE.org.md | 4-level classification system |
| Privacy by Design | never_commit rules + security protocol | Built-in data protection |
| Right to Deletion | Data retention policies | Configurable retention |
| DPO Integration | Incident response escalation | Privacy officer notification |
| **SOC2** | | |
| Security | Pre-commit hooks + security-reviewer agent | Continuous security validation |
| Availability | Kill-switch + incident response | Service continuity |
| Processing Integrity | Validation + quality-gate agent | Output quality assurance |
| Confidentiality | Data classification + context boundaries | Information protection |
| Privacy | never_commit + data handling rules | Personal data protection |

---

## Compliance Checklist

### For GDPR Compliance
- [ ] Enable data_classification in CLAUDE.org.md
- [ ] Configure never_commit with PII categories
- [ ] Set data residency requirements in org_legal
- [ ] Configure DPO contact in incident response
- [ ] Set data retention policies per classification level

### For ISO 42001 Compliance
- [ ] Document AI management system in ARCHITECTURE.md
- [ ] Enable health score tracking per repo
- [ ] Configure quarterly governance review cadence
- [ ] Maintain DECISIONS.md with ADRs
- [ ] Track cost and usage metrics in COST_LOG.md

### For SOC2 Compliance
- [ ] Enable session audit logging
- [ ] Configure pre-commit hooks on all repos
- [ ] Enable security-reviewer agent on all PRs
- [ ] Set up incident response procedures
- [ ] Configure data retention per audit requirements
