# Stage <NN>: <stage>

## Inputs
<!-- Exact absolute paths. Only what this stage needs. Earlier stages are read here, nowhere else. -->
- <project folder>/CONTEXT.md (brief, decisions)
- <project folder>/<NN>_<earlier stage>/output/<file>  (<what to use from it>)
- <API source and date range, e.g. GSC Search Analytics, last 3 months, country=<target country code>>
- <user-provided file, if any>

## Process
- Skill: <seo-research-stage | seo-writing-stage | seo-technical-stage | seo-cro-stage | seo-pr-stage> → section "<stage>"
- <2-6 bullets specific to this project: pages in scope, keyword seeds, competitors, length rules>

## Outputs
- output/report.json   (stage "<stage>", specialist "seo-pilot")
- output/report.md
- output/<data file 1>  (<columns or contents>)
- output/<data file 2>

## Gate
```
<python> <check_report.py> report "<project folder>/<NN>_<stage>/output/report.json" --stage <stage> --specialist seo-pilot --next-stages <next stage>,none
```
<!-- Add for title/meta sheets: <python> <check_report.py> meta "<sheet path>" -->

## Done when
- Gate passes, self-review done (numbers traceable, evidence fits, copy is final text)
- Project CONTEXT.md updated, user has approved moving on
