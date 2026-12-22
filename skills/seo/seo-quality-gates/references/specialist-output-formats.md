# Specialist Output Formats Reference

## When to Use
Defines the expected output formats for each specialist in report-only mode. Coordinators use this to validate and synthesize specialist outputs.

## Universal Structured Output (MANDATORY JSON)
Every specialist MUST save this JSON as `<working folder>/<specialist>/<stage>-report.json` for quality gate validation, and post only a short plain-text handoff in the chat (format in seo-output-validator):

```json
{
  "stage": "technical-audit",
  "specialist": "tech-auditor",
  "status": "complete",
  "findings": [
    {
      "title": "Missing canonical tags on 47 pages",
      "severity": "Critical",
      "evidence": "example.com-audit/crawl/canonical-report.json",
      "recommendation": "Add self-referencing canonicals to all indexable pages",
      "effort": "Low"
    }
  ],
  "artifacts": ["example.com-audit/findings/technical.md", "example.com-audit/crawl/"],
  "next_action_needed": "content-audit",
  "blockers": [],
  "summary": "Found 12 Critical, 8 High, 15 Medium issues. Top priority: canonical tags, robots.txt, CWV."
}
```

## Human-Readable Report Format (Markdown)
**Primary deliverable for user/client sharing.** Each specialist produces a markdown report with:

### Required Sections
```markdown
# <Specialist> — <Project> <Stage> Report

## Executive Summary
<2-3 sentences: what was analyzed, top findings, business impact>

## Key Findings
| Finding | Severity | Evidence | Recommendation | Effort |
|---------|----------|----------|----------------|--------|
| ... | Critical/High/Med/Low | <file path or URL> | <specific action with why> | Low/Med/High |

## Detailed Analysis
<Per-finding detail with evidence, screenshots, data>

## Priority Actions (No Timeline)
| Priority | Action | Why | Effort |
|----------|--------|-----|--------|
| P1 | ... | ... | ... |

## Artifacts Produced
- <file1.md> — <purpose>
- <file2.json> — <purpose>

## Next Stage Needed
<workflow stage name> — <why this is next>

## Blockers
- <blocker 1>
```

## Specialist-Specific Output Expectations

### tech-auditor
**Primary artifacts**: Technical_Audit_Detailed_Findings.md, Schema_JSON_LD_Templates.md, Title_Meta_Rewrite_Sheet.md, Redirect_Map.md, Screaming_Frog_Config.md
**Focus**: Crawlability, indexation, schema, CWV, on-page technical, schema gaps
**Evidence types**: Screaming Frog exports, PageSpeed URLs, GSC coverage report URLs, live page URLs

### seo-researcher
**Primary artifacts**: SEO_Research_Report.md, Keyword_Gap_Analysis.md, Competitor_List.md, GSC_Data_Raw.json, Keyword_Gap_Template.md
**Focus**: Keyword universe, competitor gaps, search intent, GSC/GA4 baselines, content gaps
**Evidence types**: GSC API responses, Ahrefs/SEMrush exports, competitor SERP screenshots

### seo-writer
**Primary artifacts**: Content_Audit_Report.md, Content_Briefs.md, Title_Meta_Rewrite_Sheet.md, Keyword_Mapping.md
**Focus**: E-E-A-T, content quality, title/meta optimization, content strategy, keyword-to-URL mapping
**Evidence types**: GSC query data, competitor content analysis, SERP feature analysis

### cro-specialist
**Primary artifacts**: CRO_Audit_Report.md, Conversion_Funnel_Analysis.md, UX_Findings.md, GA4_Setup_Guide.md
**Focus**: Conversion paths, form optimization, user journey, analytics setup, trust signals
**Evidence types**: GA4 funnel reports, heatmap URLs, form completion rates, user recordings

### digital-pr
**Primary artifacts**: Backlink_Audit_Report.md, Link_Building_Angles.md, Citation_Audit.md, PR_Outreach_List.md
**Focus**: Link profile, citation consistency, PR opportunities, brand mentions, outreach targets
**Evidence types**: Ahrefs/SEMrush backlink exports, citation tool reports, media lists

## Report-Only Mode Adaptations
When user specifies report-only mode:

| Standard Field | Report-Only Adaptation |
|---|---|
| `severity` | Critical/High/Medium/Low/Info only — **strip timeline language** |
| `recommendation` | **Plain language + business impact** ("Rewrite titles on the 5 service pages that get impressions but almost no clicks") |
| `next_action_needed` | **Workflow stage + why rationale** ("content-audit — top service keywords slipped over the last 4 months") |
| `effort` | Low/Medium/High — **resource estimate for client decision** |
| `summary` | **1-3 sentences, business impact focus** — no technical jargon without explanation |
| `evidence` | **File paths + plain-language description** of what the evidence shows |

## Coordinator Synthesis Pattern
After all specialists complete:
1. Collect all `findings` arrays from each specialist's `<stage>-report.json` file
2. Deduplicate by finding title/URL (specialists may overlap)
3. Re-sort by severity (Critical → High → Medium → Low → Info)
4. Create unified priority matrix (P1–P5) mapping to user's business goals
5. Produce:
   - `Summary_for_Client_Manager.md` — 1-page priority table
   - `Technical_Priority_Actions_Client_Ready.md` — Plain-language technical fixes
   - Master Excel deliverable with all findings

## Quality Gate Checklist for Coordinator
Before presenting to user:
- [ ] Each specialist produced both JSON (for gates) + Markdown (for reading)
- [ ] All findings have evidence paths that exist
- [ ] No timeline language in any severity/recommendation/next_action
- [ ] Each finding has plain-language "why" for client/manager
- [ ] Priority matrix (P1–P5) covers all Critical+High findings
- [ ] Client summary is 1-page with priority table
- [ ] All artifacts saved to user-specified folder