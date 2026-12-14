---
name: seo-output-validator
description: "Validates structured JSON output with evidence paths."
author: Chayan Sarkar
license: MIT
---

# SEO Output Validator

Ensures every specialist returns the mandatory structured JSON format.

## Required Output Schema

```json
{
  "stage": "string",
  "specialist": "string",
  "status": "complete|partial|blocked",
  "findings": [
    {
      "title": "string",
      "severity": "Critical|High|Medium|Low|Info",
      "evidence": "string (file/artifact path OR URL OR API reference)",
      "recommendation": "string",
      "effort": "Low|Medium|High"
    }
  ],
  "artifacts": ["string (file paths)"],
  "next_action_needed": "string (workflow stage name)",
  "blockers": ["string"],
  "summary": "string (1-3 sentences)"
}
```

## Validation Rules

| Field | Rule |
|-------|------|
| `stage` | Must match assigned workflow stage |
| `specialist` | Must match the bot's profile name |
| `status` | One of: complete, partial, blocked |
| `findings[].severity` | Critical, High, Medium, Low, Info only |
| `findings[].evidence` | Must be a real absolute file path, a URL, or an API reference with date — something you actually produced or opened |
| `findings[].effort` | Low, Medium, High only |
| `artifacts[]` | Array of existing absolute file paths (inside the project folder the coordinator gave you) |
| `next_action_needed` | Valid next stage in workflow template |
| `blockers` | Array of strings (can be empty) |
| `summary` | 1-3 sentences, professional tone |

## Specialist Instructions

**COPY THIS TEMPLATE** and fill in your results:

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

## Report-Only Mode (No Implementation)
When user specifies report-only mode:
- **Severity**: Critical/High/Medium/Low/Info only — **NO timelines, NO implementation language**
- **Recommendation**: Specific actionable advice for client/manager decision-making with "why" rationale
- **Next Action**: Valid workflow stage name with business rationale, not implementation steps
- **Summary**: Business impact in plain language, 1-3 sentences

## Common Violations (Auto-rejected)

- ❌ Plain text instead of JSON
- ❌ Missing `evidence` field in findings
- ❌ Evidence path or URL doesn't exist, is relative, or was never actually opened
- ❌ Invented severity like "Urgent" or "Severe"
- ❌ Vague recommendations like "fix it"
- ❌ Summary longer than 3 sentences
- ❌ `next_action_needed` not in workflow template
- ❌ **Report-only mode**: Timeline language ("Week 1", "by Day 3", "Q1") in severity, recommendation, or next_action_needed
- ❌ **Report-only mode**: Implementation steps ("add code", "deploy", "configure") instead of client/manager decision actions

## Coordinator Integration

Coordinator runs this validator via `seo-quality-gates` before presenting to user.
