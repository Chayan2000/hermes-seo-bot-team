# Ranking Report Ingestion Reference

## When to Use
User provides an Excel/CSV ranking report (e.g., from agency, rank tracker, Screaming Frog export) as baseline data for a new project.

## Supported Input Formats
| Format | Typical Source | Parsing Method |
|---|---|---|
| `.xlsx` / `.xls` | Agency reports, Screaming Frog, rank trackers | `openpyxl` / `pandas` via terminal Python |
| `.csv` | Ahrefs, SEMrush, Search Console exports | `csv` module or `pandas` |
| `.json` | API exports, custom tools | `json` module |

## Common Excel Structures
### Structure 1: Multi-Date Columns (Agency Rank-Tracker Style)
```
| Keyword | 31/08/2023 | 28/09/2023 | ... | 30/11/2026 |
|---------|------------|------------|-----|------------|
| emergency plumber london | 4 | 4 | ... | 1 |
```
- Row 1-3: Metadata (location, report title, blank)
- Row 4: Date headers
- Row 5+: Keyword + rank per date
- **Parse**: Skip metadata rows, use first keyword row as header detection

### Structure 2: Keyword + Current Rank + Metadata
```
| Keyword | Current Rank | Search Volume | CPC | URL | Intent |
```
- Standard columnar format
- **Parse**: Direct column mapping

## Required Output After Ingestion
Produce these artifacts in the Reports folder:

1. **`Ranking_Report_Baseline.xlsx`** — Clean copy of user file (preserved)
2. **`Keyword_Rankings_Current.md`** — Current positions table with tiers
3. **`Keyword_Rankings_Trends.md`** — 4-month + long-term trend analysis
4. **`Keyword_Gaps_From_Ranking_Report.md`** — Missing high-value keywords not tracked

## Parsing Script Template
```python
import openpyxl

def parse_ranking_report(filepath):
    wb = openpyxl.load_workbook(filepath)
    # Find sheet with keyword data (skip summary sheets)
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        # Detect header row: first row where col A = 'Keyword' or 'Keywords'
        for row_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
            if row[0] and 'keyword' in str(row[0]).lower():
                header_row = row_idx
                break
        # Extract keywords + ranks
        keywords = []
        for row in ws.iter_rows(min_row=header_row+1, values_only=True):
            if row[0] and isinstance(row[0], str):
                kw = row[0].strip()
                ranks = [r for r in row[1:] if r is not None and r != 'NA']
                if ranks:
                    keywords.append({'keyword': kw, 'ranks': ranks})
        if keywords:
            return {'sheet': sheet_name, 'keywords': keywords}
    return None
```

## Trend Calculation Rules
- **4-month trend**: Compare earliest vs latest rank in last 4 data points
- **Long-term trend**: Compare first vs last rank across all data points
- **Trend symbols**: ↑ (improved = lower number), ↓ (declined = higher number), → (stable)
- **Handle "NA" / missing**: Exclude from averages; note in findings

## Integration with Keyword Research
- Cross-reference tracked keywords with GSC top queries (impressions/clicks)
- Identify: High impressions + low rank = optimization opportunity
- Identify: High volume + not tracked = add to tracking
- Map each keyword to target URL on site (or flag as needing new page)

## Common Pitfalls
- **Date parsing**: Excel may store dates as datetime objects or strings — normalize to `YYYY-MM-DD`
- **Multiple sheets**: Agency reports often have "Summary" + "Data" sheets — find the data sheet
- **Merged cells**: Header rows may have merged cells — check `ws.merged_cells.ranges`
- **Formula cells**: Average position rows may contain `=AVERAGE(...)` — skip non-numeric
- **Rank "NA" / "Not ranking"**: Treat as >100 for calculations; flag in output