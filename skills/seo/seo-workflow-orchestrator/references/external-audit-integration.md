---
name: external-audit-integration
version: 1.0.0
description: "Integrating user-provided external audits (Semrush, Ahrefs, Screaming Frog) into existing DOCX/Excel reports"
author: Chayan Sarkar
license: MIT
---

# External Audit Integration Reference

## When to Use
User provides an external audit (Semrush, Ahrefs, Screaming Frog, Moz, etc.) and wants it integrated into existing DOCX/Excel deliverables in the reports folder.

## Supported Input Formats
| Format | Typical Source | Parsing Method |
|---|---|---|
| `.md` / `.txt` | Semrush export, Ahrefs report | Text parsing via Python |
| `.csv` | Screaming Frog exports, Ahrefs CSV | `csv` module or `pandas` |
| `.xlsx` | Semrush Site Audit, Screaming Frog | `openpyxl` |
| `.json` | API exports, custom tools | `json` module |

## Integration Workflow

### 1. Parse External Audit
```python
# For markdown/text (Semrush style):
with open(audit_path, 'r') as f:
    content = f.read()
# Parse sections by headers (## 1., ## 2., etc.)
# Extract tables using markdown table regex

# For Excel (Screaming Frog):
wb = openpyxl.load_workbook(audit_path)
# Find relevant sheets, extract issue tables
```

### 2. Map to Existing Findings
Cross-reference each external finding with existing technical audit issues:
- **Confirmed**: External audit validates existing finding → note in report
- **Expanded**: External audit adds specific URLs to existing pattern → add URLs
- **New**: External audit finds issue not in existing audit → add as new prioritised issue

### 3. Update Technical Action Plan (DOCX)
```python
import docx

doc = docx.Document('Technical_Action_Plan.docx')
# Find the correct priority table (Critical/High/Medium)
# Add rows with next sequential issue number
for issue in new_issues:
    row = table.add_row()
    row.cells[0].text = str(next_issue_num)
    row.cells[1].text = issue['title']
    row.cells[2].text = issue['evidence']
    row.cells[3].text = issue['fix']

doc.save('Technical_Action_Plan.docx')
```

### 4. Update SEO Audit Report (DOCX)
Add validation table confirming alignment:
```python
# Add after existing technical issues table
p = doc.add_paragraph()
p.add_run('External Audit Validation').bold = True

# Create table with: Issue Category, External Count, Alignment
```

### 5. Create/Update Title-Meta Rewrites (Excel)
Add sheets for external audit specific fixes:
```python
# New sheets for:
# - Duplicate meta descriptions with unique proposals per URL
# - Duplicate title tags with unique proposals per URL
# - Sitemap issues, duplicate content, over-long titles
```

## Python-Docx Patterns for Updating Existing Tables
```python
# Find table by header row content
def find_table(doc, header_keywords):
    for table in doc.tables:
        first_row = [cell.text.lower() for cell in table.rows[0].cells]
        if all(kw in ' '.join(first_row) for kw in header_keywords):
            return table
    return None

# Append rows preserving formatting
table = find_table(doc, ['issue', 'evidence', 'fix'])
for issue in issues:
    row = table.add_row()
    for i, val in enumerate([issue['num'], issue['title'], issue['evidence'], issue['fix']]):
        row.cells[i].text = val
```

## OpenPyXL Patterns for Creating New Excel Reports
```python
import openpyxl

wb = openpyxl.Workbook()
# Sheet 1: Main rewrites
ws1 = wb.active
ws1.title = 'Category'
# Write headers
for col, header in enumerate(headers, 1):
    ws1.cell(row=1, column=col, value=header)
# Write data rows
for row_idx, row_data in enumerate(data, 2):
    for col_idx, val in enumerate(row_data, 1):
        ws1.cell(row=row_idx, column=col_idx, value=val)

# Additional sheets
ws2 = wb.create_sheet('Category 2')
# ... repeat pattern

wb.save('Report.xlsx')
```

## Key Lessons from a Past Integration

### Semrush Markdown Parsing
Semrush exports as markdown with:
- Numbered sections (## 1., ## 2.)
- Markdown tables with escaped pipes (`\|`)
- URLs with escaped colons (`https\://`)

**Parse strategy**: Read as text, unescape pipes/colons, split by headers, parse tables with regex.

### Duplicate Meta Descriptions Pattern
Product variants (size/color) share identical meta descriptions.
**Fix**: Unique meta per variant highlighting the differentiator ("4ft seats 8", "6ft seats 10-12", "Red carpet 8m", "Black carpet 9m").

### Duplicate Title Tags Pattern
Tag pages duplicate product/category titles.
**Fix**: Noindex tag pages OR prefix with "Tag: " for archives.

### Sitemap Redirect Pattern
Old category slugs (rattan-2, rustic-2) in sitemap returning 301.
**Fix**: Update sitemap generator to emit only final 200 OK URLs.

### Character Limit Enforcement
**Hard rule**: All proposed titles 50–60 chars, metas 150–160 chars. No em or en dashes (— –) or "--". Validate in same code cell before saving.
```python
errors = []
for row in range(2, ws.max_row + 1):
    title = str(ws.cell(row=row, column=title_col).value or '')
    meta = str(ws.cell(row=row, column=meta_col).value or '')
    if len(title) > 60: errors.append(f"Row {row}: title {len(title)} chars OVER 60")
    if len(meta) > 160: errors.append(f"Row {row}: meta {len(meta)} chars OVER 160")
    if len(title) < 50: errors.append(f"Row {row}: title {len(title)} chars UNDER 50")
    if len(meta) < 150: errors.append(f"Row {row}: meta {len(meta)} chars UNDER 150")
    if any(d in title for d in ('—', '–', '--')): errors.append(f"Row {row}: title contains a dash; use pipes | only")
    if any(d in meta for d in ('—', '–', '--')): errors.append(f"Row {row}: meta contains a dash; use pipes | only")
if errors:
    raise ValueError('\n'.join(errors))  # Fix before save
```

### Folder Hygiene
After integration, remove the integration markdown file:
```python
import os
os.remove('Semrush_Audit_Integration.md')
```

## Pitfalls to Avoid
- **Don't append to wrong table**: Always identify tables by header content, not index (index changes when tables are added)
- **Don't save with validation errors**: Run character limit check in same execute_code call before `wb.save()` / `doc.save()`
- **Don't forget URL unescaping**: Semrush markdown escapes `:` and `|` — unescape before using URLs
- **Don't mix formats**: Keep reports folder DOCX/Excel only; integration scratch files go in working directory
- **Don't lose existing data**: Read the full existing table before adding rows; preserve all prior content