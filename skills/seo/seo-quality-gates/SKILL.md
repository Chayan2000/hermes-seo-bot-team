---
name: seo-quality-gates
description: "Validates specialist output against quality gates."
author: Chayan Sarkar
license: MIT
---

# SEO Quality Gates

Auto-checked by the coordinator before presenting any specialist output to the user.

## Gates

### 1. Structure Gate
- Output is valid JSON
- Required fields: `stage`, `specialist`, `status`, `findings`, `artifacts`, `next_action_needed`, `blockers`, `summary`
- `findings` array, `artifacts` array of paths, `blockers` array
- `severity` ∈ {Critical, High, Medium, Low, Info}

### 2. Evidence Gate
- Every finding has `evidence` field with file/artifact path
- Path exists (coordinator verifies)
- No findings without evidence

### 3. Completeness Gate
- `next_action_needed` maps to valid workflow stage
- `stage` matches assigned specialist's role
- `status` ∈ {complete, partial, blocked}

### 4. No-Hallucination Gate
- No claims without evidence paths
- No invented metrics, scores, or tool outputs
- All numbers traceable to artifacts

### 5. Actionability Gate
- Each finding has specific `recommendation`
- `effort` ∈ {Low, Medium, High}
- `summary` is 1-3 sentences, no fluff

## Coordinator Usage

```python
load skill_view(name="seo-quality-gates")
if not structure_gate(output): return "Structure gate failed: " + errors
if not evidence_gate(output): return "Evidence gate failed: " + missing_evidence
# ... all pass → present to user
```

## Failed Gate Response

```
@specialist Quality gate failed: [gate name]
Issues:
- [specific issue 1]
- [specific issue 2]
Fix and resend structured output.
```

Specialist must fix and resend — no proceeding until all gates pass.
