# Checking and editing a site's Contentful space

Use when the user points to a Contentful space open in their Chrome, or when pages return 404 and the site has a headless CMS. Goal: learn what exists, what the live site really uses, and which fields the developer can fill.

## Access
1. Attach with the CDP daemon (`references/chrome-ga4-gsc-checks.md`, Access). Get the profile's display name from `Local State`, find the Contentful tab with `Target.getTargets`, then open your own tab with that tab's `browserContextId` so the user's tab stays put. Close your tab at the end.
2. Work through the page only. Do not take tokens from the session. While checking, do not type in the editor, because Contentful autosaves edits as a changed entry. To enter approved text, use "Enter text as unpublished changes" below.

## List and read entries
1. Open `/spaces/<space>/environments/<env>/views/entries`. Click a content type in the left sidebar with real mouse events, then read table rows: entry id from the `/entries/<id>` link, name, type, updated date, status. Follow `Next` until it is disabled, and dedupe by id.
2. Cover the page type as well as the article type. The user may mention only blogs while service pages sit in another type.
3. Open `/entries/<id>` for each and read `[data-field-api-name]`: input and textarea values, plus `innerText` for rich text. Wait until at least two fields have rendered. Page bodies can sit in linked entries several levels down (page -> sections -> content blocks), so the page entry alone shows only section titles. Follow the `a[data-test-id=cf-ui-entry-card]` links until none are left (see "Read nested pages in full").
4. Save everything to JSON in the client's project folder after each entry.

### Read nested pages in full

1. Crawl from the page entries as a queue: save each entry's fields and linked ids to one JSON file after every read, and take the next unread id from it, so a stopped run resumes.
2. Use about 6 background tabs of your own in the user's browser context, each with focus emulation. One tab takes several seconds an entry, and a dozen pages can hold well over a hundred entries. Keep each job under 5 minutes.
3. Reread every block with no text and every section with no linked blocks after a longer wait (about 16 seconds), then crawl any ids that appear. Fields render before their content, so two matching reads can both be empty. Analyse only when no empties remain, or name the ones that are truly empty.
4. Rebuild each page as headings plus text in one file per page, then close your tabs.

### Compare old CMS text with the new Word files

When the user asks whether a Word file matches the CMS page, compare the full body text. If only titles and headings were saved, say so and offer the full read.
1. In code, count shared 6-word phrases and find the longest shared run per page. Answer first: same, partly reused, or different.
2. List what makes the old text unsafe to reuse: button links to another website, delivery promises beyond the homepage, claims the fact-check disproved. Check the button link fields, because they are not in the body text.
3. Check which topics the old text covers and the new text lacks. A keyword miss is only a lead: search the new text for other wordings before reporting a gap.
4. Report the gaps worth adding with their pages, and offer to write them fresh from official sources. Leave out coverage claims the client has not confirmed.

## Compare with the live site
1. Get the HTTP status for every slug. `Published` in the CMS does not mean live.
2. For live pages, check whether the entry's long text lines appear in the live HTML, and compare title and meta. Matching text supports that the site reads the entry; a live page with different title and meta suggests it is managed elsewhere.
3. Ask the developer which system serves each page type before changing any handover file. Blogs can come from Contentful while landing pages come from WordPress, and then the old page entries are leftovers that nobody should edit or restore. Until the developer answers, give the cause of a 404 only as likely.
4. Map fields to output: which field gives the title tag, the H1 and the meta description, and whether SEO title and schema fields exist. If one field feeds both title and H1, the separate texts in the Word files cannot both be used until a field is added.

## Report and update the handover
- Give counts: entries per type, how many are live, how many return 404, which planned items have no entry.
- Add a `Where to edit` column to the developer checklist: the entry link for types the live site reads from Contentful, or the other system's name. Change `Create new page` to replacing text only when the developer confirms the site reads that entry.
- If the site does read the type, warn that restoring it can put every old entry live with old text, including pages planned for redirect. New text and redirects come first.
- Give the user a short message for the developer. If the developer's answer changes the picture, correct the checklist and tell the user not to send the earlier message.
- If content will move to another system, ask for unchanged URLs, the latest text carried over, and separate SEO title, meta and schema fields.
- Offer to enter updates as unpublished changes, and leave out items waiting for approval or a legal check. Name the items with live URL and file path in the offer, so the user knows what "go" covers.

## Enter text as unpublished changes

Use when the user approves putting finished text into entries. Autosave turns a published entry to `Changed`; the live page keeps the old version until someone clicks `Publish changes`. Never click it unless the user says to publish.
1. Save the old title, description and body (text and HTML) to the project folder, and append each field to `change-log.csv` before typing.
2. Before each entry, post its URL and a current/new table for every field.
3. Prepare the body HTML without its H1 and summary line, because the title and description fields already hold them. Where one title field feeds both the title tag and H1, use a text of 50-60 characters that works as both.
4. Turn on `Emulation.setFocusEmulationEnabled` so a background tab accepts input. Plain input: focus, select, `Input.insertText`. Rich text: click inside `[data-field-api-name=<field>] [data-slate-editor=true]`, send Ctrl+A as a key event with `commands:["selectAll"]`, and continue only if the selection covers nearly the whole text.
5. Insert rich text with a synthetic `beforeinput` event: `new InputEvent('beforeinput',{inputType:'insertFromPaste',dataTransfer:d,bubbles:true,cancelable:true})`, where `d` holds `text/html`. The Slate editor handles this event and ignores a synthetic `paste` event. This also leaves the user's clipboard alone.
6. Compare counts of headings, links, tables, rows and list items with the source HTML. Then reload the entry and compare the full text (whitespace and zero-width characters removed) and the ordered link list. Confirm the slug did not change when the title did, the state is `Changed`, and the live page still shows the old version.
7. Finish one entry before starting the next. Close your tab at the end.
8. Reply with a link to each entry, what changed, how to publish, where the old text is, and what still needs a look: a feature image may carry the old title, or the image field may be empty. Name any finished item you left out and why, because the user counts the set and will ask about the missing one. Offer to publish and then check the live pages.

### Small fixes inside existing text (dead links, single sentences)

Use for a fix list, where the rest of the article must stay exactly as it is.
1. Read all target entries first: title, slug, description, body `innerHTML`, link list, state, and the count of `[data-slate-void=true]`. Confirm the text still matches the fix list. If a body has embedded items, edit it in the editor instead, because replacing the whole body would drop them.
2. Convert the body with `scripts/slate_html.py` `ser()`, and check that its plain text equals the editor's text. Apply the fixes with `apply_edits()`, using the full surrounding sentence so the result reads correctly; it stops unless each old fragment occurs exactly once.
3. Before saving, count the changed paragraphs, check that new links return 200, and compare the new titles and metas with the fix list.
4. Insert `for_paste()` output with the method above. Reload the entry and require `ser(reloaded) == edited text`. This also proves that bold, headings and tables survived, which a plain text comparison does not.
5. Take the first entry through the whole cycle alone. Then post one current/new table for the rest and run them in a loop that stops at the first error, so a method fault touches only one entry.
6. Tell the user which on-page headings change with the title when one field feeds both, and that text outside the listed fixes was not fact-checked. Record `saved as unpublished changes` in the fix list, checklist and action plans.

## Create and publish a new entry (new blog)

1. Before creating, check the body links return 200 and read how a live entry of the same type fills author, date and image, so the new one matches. Where one field feeds the title tag and H1, replace a ` | ` in the title with a colon so it reads as a heading, and tell the user.
2. In the entries list click `[data-test-id="create-entry-button"]`, then the content type in the menu. The menu items have no menu role, so find the type by its visible text and position. Take the entry id from the URL.
3. Fill title, then slug (set it yourself and re-read it, because the title generates one), author, description and body (`beforeinput` method above). For the date, set the timezone select first, type the date, press Tab, and re-read all three controls.
4. Image: open `[data-test-id=link-actions-menu-trigger]` in the image field and click `[data-test-id="linkEditor.createAndLink"]`. Set the asset title, then use `DOM.setFileInputFiles` on the file input. The page does not print the file name, so confirm the upload by the `ctfassets` URL holding the asset id. Publish the asset before the entry, or the live page has no image.
5. Reload the entry and compare every field, the ordered links, tag counts and image state with the source. Publish only when all match, then check the live page: title, H1, meta, all text blocks, links, image, canonical, noindex.
6. Take the first entry through the whole cycle alone, then run the rest through one function that stops at the first failure.
7. Check the article index and the sitemap at the end. The sitemap can lag the page, so recheck it later before asking the developer to act.
8. The CMS copy is now the master. Tell the user that a later migration must copy from the CMS, not from the Word files, once live text has edits the files lack.

### Add or replace the image on an existing entry

1. Dump the entry first and save it, so the old asset id is on record. Continue only from state `Published`.
2. If the image field is filled, open `[data-test-id=cf-ui-card-actions]` inside it and choose `Remove`. This only unlinks the asset, which stays in the media library. Continue when the empty-field button `link-actions-menu-trigger` is back.
3. Create, upload and publish the new asset as in step 4 above. Then reload and require that title, slug, author, description, date and body are unchanged and the field holds the new asset id.
4. Publish the entry and wait for the asset id in the live HTML. Confirm visually with a screenshot; read images from `document.images`, because the template may have no `main` element.

### Script details that cause false stops
- After a long pause the daemon's connection may have timed out: a job that returns nothing means restart the daemon, clear its `ready` file and old jobs, and reattach to the tabs. Session ids from before the restart are invalid.
- Compare an image by its asset id, not by the field's HTML, because the editor generates new ids on each load.
- The bold count can rise when a link splits a bold phrase. Text, links and block tags are the test.
- Make the edit function resumable: if the entry is `Changed` and equals the planned text, go straight to publish instead of editing again.
- Give every daemon job a unique name, so an old output file is never read as the new result.

## Publish when the user says so

1. Take one entry at a time. Reload it and repeat the full text, link, title, description and slug comparison, because the draft may have been edited since. Publish only if every check passes and the state is `Changed`; make the script stop otherwise.
2. Click `[data-test-id="change-state-published"]` with real mouse events, after confirming its label says `Publish`. Wait for the state `Published` and read the notification text.
3. Fetch the live page about 30 seconds later, even if the developer quotes a longer delay. Check status, title, H1, meta, every text block, links, table and H2 counts, canonical and noindex. If the old version still shows, say it is pending. Move to the next entry only when the page is right.
4. Log old and new values before the edit, but log the publish result only after it is confirmed. A line written in advance records a publish that may have failed.
5. Keep screenshots out of the verify job: a capture on a background tab can time out and look like a failed check.
6. If an item is waiting for a legal or client check, show the exact claims to be checked and offer to wait or publish now. If the user chooses to publish, recheck the claims against the saved sources, publish, and record the check as still open in the checklist and action plans.
7. Set the checklist, `Developer handover` tab and every matching blog calendar row to published with the date. Keep work that remains, such as schema, in the note.
8. Reply with live links, new titles, image gaps, what is still open, and Request indexing in Search Console as the user's next step.
