# Working Folder Convention

## Standard Project Structure

All specialist work follows this layout under the project folder the coordinator agrees with the user:

```
<Project folder>\                        # Coordinator sets this per project
  work\                                   # Specialist working files (read/write)
    <specialist>\                         # seo-researcher, tech-auditor, seo-writer, cro-specialist, digital-pr
      <stage>-report.md                   # Readable Markdown report for this stage
      <stage>-report.json                 # Structured JSON the coordinator validates (never pasted in chat)
      *.csv, *.xlsx, *.md                 # Supporting data files
  <final deliverables>                    # Coordinator only: client-ready Word / Excel files
```

## Path Rules for Artifacts

- Always use absolute paths in `artifacts[]`, `findings[].evidence` and the chat handoff.
- Your folder is `<Project folder>\work\<your profile name>\`.
- The coordinator assigns the project folder: never assume or hardcode one.
- Citing another specialist's file is valid when it exists in the shared working folder and you opened it (e.g. `<Project folder>\work\tech-auditor\schema-gap-analysis.md`).
- Name report files after the assigned stage so a later stage never overwrites an earlier one.

## Coordinator's Final Deliverables

Saved to the reports folder (not in `work\`), in the formats the user asked for, e.g.:
- `<Project> - SEO Audit & Action Plan <date>.docx`
- `<Project> - SEO Action Pack <date>.xlsx`
