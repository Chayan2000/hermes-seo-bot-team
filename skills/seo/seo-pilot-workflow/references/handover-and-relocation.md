# Developer handover folder and moving a project

## Developer handover folder

Use when someone else will publish the pages and blogs. The folder must work alone, without the project files or the chat.

1. List every finished docx/xlsx on disk and read the status columns in the action plan first, so nothing is missed or sent twice. If the site has a CMS you can view, check it now (`references/contentful-check.md`): it decides whether title, meta and schema have fields. Ask the developer which system serves each page type before labelling tasks "create" or "replace", because an entry can exist in a CMS the live site no longer reads.
2. Create `<project>/Developer-Handover/` with:
   - `00_START-HERE_Developer-Checklist.xlsx`
   - `01_New-Service-Pages/`
   - `02_Update-Existing-Blogs/` (full replacements plus the small-fix list)
   - `03_New-Blogs/`
   - `04_On-Hold_Do-Not-Publish/`
   Number the files in publishing order. Include only docx and xlsx. Leave out fact-check logs, JSON, markdown and combined duplicates.
3. Work on copies. Replace the internal banner line in each Word file with one instruction: create a new page, replace the existing text, publish a new article, or on hold. Put the feature image inside each new blog's Word file, because loose image files are not sent. Match image names by prefix, since they can carry extra title words.
4. Scan the copies for internal names, local paths and placeholders, including notes that point to files the developer will not receive.
5. Checklist tabs:
   - `Read first`: a colored summary on top (Done, Do now, Wait, On hold, each with counts and row numbers), then short steps, including where the schema goes and adding pages to the sitemap, and last the date the statuses were checked live.
   - `Pages and blogs`: task, address, relative link to the Word file, title, meta, H1, note, developer status dropdown, date done. List every page and blog, including ones that only had small fixes, or the reader's count will not match the site. Give every row a plain note saying what it waits for, and color the status cells.
   Freeze only the header row, and check that filters and dropdowns cover rows added later.
   - `Titles and metas`: existing pages, current and new text. Confirm the current text still matches the live page.
   - `Redirects`: mark the ones waiting for the client.
   - `Links after launch`: links between new pages, to add once both are live.
   Choose the link type by how the folder is shared: relative links for a zipped folder, Drive file links when the checklist is opened in Google Sheets, which cannot follow relative paths (see "Word file links for Google Drive").
6. Carry every condition into the checklist: new blogs the user paused, pages waiting for the client, and legal deadlines needing a qualified check. The developer sees the sheet, not the chat.
7. Check all outbound links in the final files. An official site that times out in a script is unverified, not broken: open it in the browser before reporting it.
8. Back up both action plan workbooks, then update them:
   - Add a first tab `Developer handover` with content status, live status and file path for each item.
   - Add status columns to the priority list and broken links tabs.
   - Point the `Word file` cells at the handover copies.
   Keep "written" and "live on site" separate, and say plainly which priority rows are not started. Diff all cells afterwards.
9. Run the `meta` gate on the checklist with `--url-col`, `--title-col` and `--meta-col`, and render one Word file from each folder.
10. Reply with the main folder path, the checklist path, a table of the folders, the action plan paths, and what must be settled before publishing. For a zipped handover, tell the user to send the whole folder; for Drive, give the sheet link.

## Status update ("update the excel with what we have done")

Scope first: if the project has a developer checklist the user shares, that is the only sheet to update, and the summary goes in its `Read first` tab. Use the multi-workbook steps below only when the user asks for the action plan, the action pack or "all the sheets". Say in the reply which older workbooks are no longer being updated, so nobody shares a stale one.

1. Check the live site first: status, title, meta and feature image of every page and blog in the trackers. Then list every workbook in the project and compare every tab, because older tabs keep stale wording. "All the sheets" includes the developer checklist, fix lists and their copies in `deliverables/`; leave stage-folder working files as a record and say so. If the check disproves something you told the user earlier, say it at the top of the reply.
2. Back up the workbooks and check for `~$` lock files. Put a one-page `Work status` tab first (work, total, done and live, status, waiting for, see tab), then a tab per type: blog updates with old and new title and meta, service pages, new blogs. Include live link, CMS entry and Word file.
3. Correct the older tabs that disagree (`Developer handover`, priority list, existing pages, calendar) in the same pass, and the developer checklist. Once blogs are live and edited in the CMS, state in the checklist that their Word files must not be pasted again, because they lack the later links, corrections and images. Give links the developer can add now their own tab, separate from links that wait for new pages.
4. Compare the CMS's old entries with the plan: a page that returns 404 and appears in no tab needs its own row marked as a decision.
   When a later finding changes the picture behind an earlier recommendation (e.g. pages we proposed to rebuild turn up in the CMS), add one tab that tells the story: a few plain lines on top (what we suggested, what we found, what it means, what we will do), then one row per page with decision group, first suggestion, found or not with a link, live status, what we will do and waiting for. A column in a status tab is not enough, because the user cannot see which pages are affected or whether the plan changed. Write "not found", never "never existed".
5. After each later publish or new audit, update the sheet in scope in the same turn. When the user has asked for several workbooks, change the same rows in each, keep each workbook's own tab names in the links, and compare the shared tabs in code.
6. Reply with a short status table, what is waiting and on whom, and the full file paths.

### "What is left?"

Answer from the `Work status` tab, grouped by who must act: developer, client, qualified reviewer, user, and you once they have. Name the one item that matters most, with its number. End with what you can start now without waiting for anyone, and offer the first one.

### Redirects the user approves

Find where the site sets redirects before promising them: response headers show the host and framework, and a site built with a code framework sets them in its code or hosting, not in the CMS. If you have no access there, say the redirects are not live, mark them `Ready` in the checklist and every action plan, and give a copy-ready message for the developer that lists the pairs and names the rows on hold. Test each redirect after the developer reports it done.

## Updating a handover later

List the project folder before editing, because the user may have renamed the folder or checklist. Keep their names, never recreate the old ones. The same goes for columns the user has moved: find columns by header text, not position, and do not write to a workbook that has a `~$` lock file. Test the relative links, then fix the absolute paths to it in both action plans and confirm each one exists.

### Update the checklist without losing the user's edits

1. Read the saved file fresh, back it up, and keep a copy of every cell value before writing.
2. Recheck the live state of every row: page status, titles, redirects and links.
3. After saving, compare with the copy and require that only the intended columns changed. Test that every Word file link still resolves.
4. Recheck every row number quoted in `Read first` and in notes against the current `No.` column. The user reorders and renumbers rows, and a stale number sends the developer to a finished or on-hold item.

### Word file links for Google Drive

1. Open the Drive folder in the Chrome profile the user names and attach with the CDP daemon. If the folder path starts with `Computers`, it is synced from the local disk: edit the local workbook and let it sync, instead of uploading a second copy.
2. Open each subfolder and read `[data-id]` elements: the id is the file id, and the label holds the file name and `Shared`. Match every id to the sheet by folder plus file name, and stop on a missing or duplicate match.
3. Set only the hyperlink target to `https://drive.google.com/file/d/<id>/view`. Keep the visible text, row order and formatting, and compare all cell values with the copy.
4. Fetch each link signed out and compare the page title with the file name, so access is tested as the developer will see it. Do not change sharing settings; report who can open the files, including on-hold ones.
5. Download the Drive copy of the checklist and confirm it holds the new links before saying it is done. Tell the user to refresh an open sheet.
6. A Drive link follows the file id. Edit a Word file in place; after a file is deleted, re-uploaded, or moved between folders by copy and delete, read its id again and update the sheet.

### Review pages that are on hold

Use when the user asks to approve held pages if the client's own content answers the question.
1. Write down the reason for each hold first. Evidence that the service exists settles "does the client offer this"; it does not settle a page competing with the homepage or another live page.
2. Read the old CMS text in full, then every live page in the sitemap, and give most weight to what the live site lets customers order. A mention of something as background is not an offer of that service.
3. Approve only the pages whose reason is answered. For the rest, say what is still open and recommend one outcome, such as drop, redirect, or use the text as a blog guide.
4. For each approved page, make all the linked changes together: remove the hold banner, move the Word file to the new pages folder with the next number, then update its task, status, note, file link, redirect row, sibling links and the `Read first` counts.
5. Reply with a decision table (page, decision, what was found) and the exact client questions that remain.

### Add text to finished Word files

1. Read the current paragraphs first, so the new text does not repeat or contradict the page. Check that the offer is possible with the client's order form; old copy can promise options the form does not accept.
2. Check each legal or official fact on the source page before writing, and link it inline. If the client's supply of a product is unconfirmed, word it as a question to the client and say so in the reply.
3. Back up, then insert after an anchor paragraph that occurs exactly once, copying the paragraph style, bold lead-in and link format already in the file. Make the same edit in the handover copy, the `deliverables` copy and its body HTML, so they do not drift.
4. Assert that the old paragraphs are unchanged around the inserted block. Then export to PDF (Word or LibreOffice) and look at each new section. When running the system Python from the agent's own Python session, remove `PYTHONPATH` and `PYTHONHOME` from the environment, because the agent's own packages otherwise shadow the installed ones.
5. Reply with a table of file and what was added, and what did not change. Record the change in the existing `Note` column, not a new tab.

## Moving a project into the projects home

1. Look in the projects home (the folder your instructions name; ask if it is not set) for the client's folder, in its `Clients` folder and at the top level, and check for open Office lock files (`~$`) and long paths.
2. Copy the whole project, not only the newest folder, because reports and workbooks refer to each other by absolute path. Compare file hashes between the two copies.
3. In the new copy, rewrite the old root in text files and in xlsx cells and hyperlinks. Match the `\`, `\\` and `/` forms, because JSON and scripts store paths differently. Leave the backup folders unchanged. Scan docx files for the old root too.
4. Test that every path in the workbooks and every checklist link exists, then re-run one report gate.
5. Give the new paths, warn that edits in the old folder will not carry over, and ask before deleting the old folder.
