---
name: seo-workflow-orchestrator
description: "Orchestrates multi-stage SEO workflows with checkpoints."
author: Chayan Sarkar
license: MIT
---

# SEO Workflow Orchestrator

This skill is loaded by the **seo-coordinator** bot to manage end-to-end SEO workflows with enforced human checkpoints.

## Core Principle

**NEVER proceed to the next stage without explicit user approval.**
Each stage produces a structured artifact → coordinator presents it → user says "continue" / "approved" / gives feedback → next stage.

## Workflow Templates

### 1. Full Site Audit
```
Stage 1: tech-auditor → seo-technical + seo-audit (crawl)
Stage 2: seo-researcher → seo-cluster + keyword-intent-mapping
Stage 3: seo-writer → seo-content (E-E-A-T audit)
Stage 4: cro-specialist → conversion-impact (CRO review)
Stage 5: digital-pr → seo-backlinks + ethical-digital-pr
Stage 6: coordinator → synthesis report (ACTION-PLAN.md)
```

### 2. New Page Launch
```
Stage 1: seo-researcher → seo-content-brief (keyword + competitor gaps)
Stage 2: seo-writer → source-grounded-content (draft)
Stage 3: tech-auditor → seo-schema + seo-technical (pre-publish checks)
Stage 4: coordinator → final QA + publish coordination
```

### 3. Content Refresh
```
Stage 1: seo-researcher → seo-drift + seo-content (what changed)
Stage 2: seo-writer → content-refresh-cannibalization (merge/retain/rewrite)
Stage 3: tech-auditor → seo-schema (validate/update structured data)
Stage 4: coordinator → final review
```

### 4. Local SEO Campaign
```
Stage 1: seo-researcher → seo-local + seo-maps (local visibility)
Stage 2: seo-writer → local-business-seo (location content)
Stage 3: tech-auditor → seo-schema (LocalBusiness JSON-LD)
Stage 4: digital-pr → ethical-digital-pr (citations)
Stage 5: coordinator → final report
```

## Coordinator Protocol

When user gives a high-level goal:

1. **Identify** which workflow template matches (or create custom)
2. **Announce** the plan: "I'll run [workflow] in [N] stages. Stage 1: [specialist] does [task]. Shall I start?"
3. **Wait** for user "continue" / "approved"
4. **Assign** stage to specialist via `@mention` in group chat
5. **Receive** specialist's structured output
6. **Present** to user with summary + artifacts
7. **Wait** for user approval
8. **Repeat** for next stage
9. **Compile** final deliverable

## Structured Output Format (MANDATORY)

Every specialist MUST return this JSON structure:

```json
{
  "stage": "technical-audit",
  "specialist": "tech-auditor",
  "status": "complete",
  "findings": [
    {
      "title": "Missing canonical tags on 47 pages",
      "severity": "Critical",
      "evidence": "Crawl data: example.com-audit/crawl/canonical-report.json",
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

## Quality Gates (Auto-checked by Coordinator)

Before presenting to user, coordinator verifies:

| Gate | Check |
|---|---|
| Structure | Output is valid JSON with all required fields |
| Evidence | Every finding references a file/artifact path |
| Severity | Only Critical/High/Medium/Low/Info allowed |
| Completeness | `next_action_needed` maps to a valid workflow stage |
| No hallucination | No claims without evidence paths |

If gate fails → coordinator sends back to specialist with specific fix needed.

## Usage

```
# In coordinator's system prompt or when invoked:
load skill_view(name="seo-workflow-orchestrator")
# Then follow the protocol for the requested workflow
```
