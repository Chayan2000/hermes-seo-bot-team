# Unique metas for dated report archives (daily / weekly reports)

Use when many report pages share a description or follow one template, and the page holds little beyond a heading and an embedded PDF.

1. Group live pages by identical meta description. Fix every page in each group, not only the number in the plan.
2. Compare the date or week in the slug, title, H1, meta and PDF for EVERY report page, not just the duplicates. Copied templates leave the previous report's date behind. When they disagree, trust the H1 and PDF together, correct the title and meta, and keep the URL.
3. Get the facts from the report itself. Find the PDF URL in the viewer's markup, download it and extract the text. A few characters per file means the pages are images: render them with PyMuPDF.
4. For image PDFs, crop the figures area of the relevant pages and stack about 7 reports per contact sheet, each row labelled with its file name. Page counts differ between reports, so confirm which page holds each figure instead of assuming a fixed position.
5. Enter the figures as a table keyed by slug, then check that table against the contact sheets a second time before building, because one misread number becomes a false published claim.
6. Read the labels, not just the numbers: a report dated one day can carry next-day prices, and the period a figure refers to can change between reports. Do not word the meta in a way that hides this.
7. Build each meta from date + 3-4 figures, with a few alternative endings tried in code until the length is 150-160. Shorten the month in the title when the full date passes 60 characters.
8. Assert uniqueness across the whole site (new values plus unchanged pages), not only within the sheet.
9. A report page with no PDF or text is a question for the client. Do not write figures for it.
