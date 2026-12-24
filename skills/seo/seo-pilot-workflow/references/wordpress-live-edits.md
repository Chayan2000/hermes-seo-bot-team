# Editing a WordPress site in the user's signed-in Chrome

Use when the user asks in chat to apply approved SEO changes. The Yoast title/meta route below is proven in the classic editor (`#publish` and hidden Yoast inputs), for custom post types and for Elementor-built pages. Yoast social text, image alt text, schema snippets and links inside Elementor text have their own sections. For block-editor pages and other Elementor widget types, inspect the editor first and prove the method on one page before going on.

## Plan for approval (when the user asks to see the changes first)

1. Nothing is saved until the user approves. Do the read-only backup pass first, because the stored values decide what the fix is. When the job comes from a task list, add a column naming the list item each row serves; a row with no item goes to a separate "outside the list" tab, not into the approval set.
2. Build one workbook, `<Client> - Planned Changes for Approval.xlsx`, with one tab per change type (titles and descriptions, noindex, headings and text, image alt, links, redirects, technical). Every row has the page, current value, exact new value and the reason. For titles and descriptions add character counts and the raw stored field, so the same file feeds the before/after report.
3. Take titles, descriptions and page notes (redirect X, noindex Y) from the client's keyword sheet word for word. Where a sheet value breaks the length rule, extend it and mark it as changed. Mark any page that is not in the sheet as written by us.
4. In code, assert title and description lengths, and that the alt-text list matches the image list. Look at the images on a numbered contact sheet before writing alt text, and leave decorative icons empty.
5. Keep three things apart: ready to apply, needs a user decision (redirecting duplicate pages the sheet does not name, footer items with no page behind them), and not changing, with the reason. External links that returned 404 to a script are "open in a browser first", because some sites refuse scripts.
6. In the chat show the new titles and a short line per section, then ask for "approve all" or section numbers plus the open decisions. Take a fresh backup before the first save.

## Before the first save

1. Connect once with `scripts/cdp_daemon.py` (tell the user to click Allow in the same message). Do not kill the daemon between updates.
2. List only tabs on the client's domain. Read the site name, the signed-in display name and the admin menu (it shows the SEO plugin). Never read cookies or passwords.
   If no tab on the domain is open, do not conclude that access is missing. Group the open tabs by `browserContextId`, open `/wp-admin/` in a temporary background tab per profile, and see which one lands on the Dashboard. Close the temporary tabs. A 404 on `/wp-login.php` only means the login address is hidden.
3. Open ONE separate editing tab with `Target.createTarget`, passing the `browserContextId` of the signed-in WordPress tab so it opens in the right profile. Run everything through that tab's session, because the user may close the dashboard tab and end its session. Ask them to leave the editing tab open.
4. Load the new values from the approved Excel file, not from chat, and split the rows: agreed scope, extras awaiting approval, pages a colleague edited recently. Edit only the agreed scope. When the user says to implement "according to the strategy", take the split from its approval table: metadata, schema, alt text and links on existing wording usually proceed, while any new copy (category text, blog, GBP post, a link that adds a sentence) waits for client approval.
5. Read the current value of every planned field in one read-only pass and save it as a JSON backup in the project folder, so each announcement quotes the real old value and an unexpected state shows up before the first save.

## Each update

1. Post a short message: page URL, field, current value, new value with its character count. Then save without waiting, unless the user asked to approve each one.
2. Block the save if the title is outside 50-60 characters or the description is outside 150-160 (60 and 160 are allowed).
3. Fetch the live page and stop if its title or meta differs from the sheet's current value: someone changed it since the audit.
4. Get the edit URL from `#wp-admin-bar-edit a` on the live page fetched with the session. In the editor confirm: permalink matches, `#original_post_status` is `publish`, the button says `Update`, and `#post-lock-dialog` is hidden (nobody else is editing).
5. Append old and new values to `<project folder>/change-log.csv` before saving. An empty Yoast title means the template default was in use; log it as empty, because undoing means clearing the field.
6. Set the Yoast fields through its store, since Yoast overwrites values typed straight into the hidden inputs:
   `wp.data.dispatch('yoast-seo/editor').updateData({title, description})`
   Wait 2 seconds, confirm `#yoast_wpseo_title` and `#yoast_wpseo_metadesc` hold the exact new text, then click `#publish`.
7. Wait for `#message` to contain "updated". Do not wait for `message=` in the address: WordPress strips it after loading, so the wait runs to its timeout.
8. Fetch the live page twice, plain and with a cache-busting query, and compare title and meta exactly. Compare H1, visible text, PDF links, canonical, robots and schema types with a copy taken just before the save.
9. Report the result in one line, then announce the next page. On any failure, stop, check whether the live page changed, and tell the user before retrying.

If a script's live fetch gets a 403, fetch the page from the signed-in tab instead of changing the User-Agent to pose as a browser. A page takes about 20 seconds to save and check.

## All in One SEO (AIOSEO) sites

Prove each kind of save on one page before a batch, and compare the WordPress fields (title, content, excerpt, slug, status, parent) and the live H1 before and after, not only the SEO fields: a save can report success, show the right title live and still damage the page record.
1. Fetch `/wp-admin/post.php?post=<id>&action=edit` from the signed-in tab and decode the JSON object after `"currentPost":` (Python `raw_decode`). It holds `title`, `description`, `default`, `noindex`, `canonicalUrl` and the social fields. `GET /wp-json/aioseo/v1/post?postId=` answers 200 with empty data, so do not read it as "no values stored".
2. Values such as `#post_title #separator_sa #site_title` and `#post_content` are the default template. `#post_content` copies raw page text, so widget error text or counters in a live description come from there: the fix is a written description, not a widget repair. Log the template string as the old value.
3. `/wp-json/aioseo/v1/options` returns the settings. `tools.robots.robotsDetected: true` means a real robots.txt file exists on the server, so the plugin's robots editor alone may not change it. `sitemap.llms` is the built-in llms.txt switch.
4. List pages with `/wp-json/wp/v2/pages?per_page=10&_fields=id,link,status,title,modified`; a large `per_page` with `context=edit` can return 500 on Elementor sites.
5. Read the redirect plugin's existing rules before planning redirects: older rules may point at the page you are about to redirect, and need repointing to avoid a chain.
6. Do not save titles through `/aioseo/v1/posts-list/update-details-column`: it stores the SEO title and description but blanks the WordPress page name, which also removes any H1 built from it. If that has happened, POST `{title: <old name>}` to `/wp-json/wp/v2/<type>/<id>` from the backup; the SEO fields survive.
7. Per-page robots: take the whole `currentPost` object, HTML-decode `title` and `description`, set `default:false, noindex:true`, and POST it to `/wp-json/aioseo/v1/post`. This leaves the WordPress fields untouched and also drops the page from the sitemap. It is the first route to try for titles and descriptions too, tested on one page.
8. Settings: POST only the changed branch to `/wp-json/aioseo/v1/options`, e.g. `{options:{sitemap:{llms:{enable:true}}}}`. Sending the full `options` object back can be refused with a 404 and save nothing. Hiding a whole post type or taxonomy is `show:false` in `dynamicOptions.searchAppearance`, read from `"dynamicOptions":` in the Search Appearance page source and posted as `{dynamicOptions}`. Diff the settings before and after every save.
9. If the per-page save is refused for one page, exclude it with `sitemap.general.advancedSettings` (`enable:true`, `excludePosts` as a list of JSON strings holding value, label, type and link).
10. llms.txt is generated a few minutes after the switch is turned on, so re-check before calling it failed.
11. `POST /wp-json/aioseo/v1/tools/delete-robots-txt` removes the physical file. Save a copy first. If the old text is still served, read `cf-cache-status`, `age` and `last-modified`: a Cloudflare HIT is an old copy, not a failed delete.
12. Categories: never POST a term to `/wp-json/aioseo/v1/post`. It treats the term ID as a post ID (403 at best, the wrong page at worst). Use one active WPCode PHP snippet (location `frontend_only`) keyed by term ID with the filters `aioseo_title` and `aioseo_description`. On Hello Elementor also return true from `hello_elementor_page_title` and set the H1 with `get_the_archive_title`. Check every category plus a few control pages, and tell the user these values are edited in the snippet, not the SEO box.
13. If a per-page save returns 404, confirm nothing changed, log it as NOT SAVED and do not guess the cause. The same snippet filters can carry that page's title and description.
14. Count Chinese, Japanese and Korean characters as two when checking title and description length.
15. Before calling a linked page gone, look up its ID or slug in WordPress: it may only have moved, so the link needs repointing rather than removing.

## Redirects and caches (301 Redirects plugin, LiteSpeed, Cloudflare)

1. Save the existing rules as a backup, then add or edit rules through the plugin's own AJAX action (`eps_redirect_save`, nonce in `var eps_301` on its settings page; `id` empty for a new rule, `url_to` is the post ID).
2. A saved redirect does nothing while LiteSpeed serves the cached old page. Purge that one URL with the admin bar's `purge_front` link, sending the page as referrer, then test.
3. Test redirects on the plain URL. This plugin matches the full address, so a cache-busting query skips the rule and shows a false 200 or 404. For the same reason, run the after-crawl of redirected URLs without a query string, and tell the user that addresses with tracking parameters do not redirect.
4. A 403 with `cf-mitigated: challenge` is a Cloudflare rule on that path. Check whether the audit crawl already had it, report it as needing Cloudflare access, and carry on with the other rules.
5. Set redirected pages to noindex or exclude them, because the plugin leaves them in the sitemap.

## Double page load from LiteSpeed Guest Mode

`guest.vary` in the page source plus two document requests in Lighthouse means Guest Mode reloads the first visit. Run three mobile Lighthouse tests per page before the change, switch off Guest Mode only, confirm by a settings diff that nothing else changed, purge the LiteSpeed page cache, and run three more. Report medians and also any measure that got worse (blocking time can rise while the score and largest paint improve).

## WooCommerce products

Clicking Update resubmits the whole product form, so a meta edit can also change the price or description.
1. Snapshot `#title`, `#_regular_price`, `#_sale_price`, `#_sku`, `#excerpt`, the post status and the schema box before editing. Assert they are unchanged just before the click and again after the reload, and compare the live price too.
2. Put the meta and schema changes for one product into one save.
3. Read WooCommerce's own stock status (`#_stock_status`) before publishing schema that says `InStock`.

## Yoast social title and description

1. Read `og:` and `twitter:` title, description and image on the live page. A page duplicated from another keeps the source page's social values, so compare them with the page topic whenever you edit its title.
2. Set Facebook/LinkedIn text through the store: `setFacebookPreviewTitle` and `setFacebookPreviewDescription`. The X getters can return empty while the hidden inputs hold old text, so set `#yoast_wpseo_twitter-title` and `#yoast_wpseo_twitter-description` directly.
3. Before clicking Update, snapshot all social, title and meta inputs and assert that only the four intended ones changed. Afterwards check the live tags.
4. The social image is a separate change: report a wrong one and ask which image to use.

## Image alt text

1. Get the media ID from the `wp-image-<id>` class, then read `/wp-json/wp/v2/media/<id>?context=edit` from the admin tab with the `X-WP-Nonce` header (`wpApiSettings.nonce`, or the text returned by `/wp-admin/admin-ajax.php?action=rest-nonce` when that object is not on the page). Confirm `source_url` matches and `alt_text` is still empty.
2. Log it, POST `{alt_text}` to the same endpoint, and confirm the value in the response.
3. Check the live `<img>`. Elementor pages can stay empty after a correct media save, because rendered widgets are cached and an image widget can also store its own `alt`.
4. If it is still empty, announce and log a no-change Update of the page, then check live again. This is enough for some pages.
5. If it is still empty, fix the widget on that page in the same session instead of waiting for a cache to expire. Open `post.php?post=<id>&action=elementor`, search `elementor.elements.toJSON()` for the file name, and read that widget's `image` setting. When `image.alt` is `""`, confirm `image.id` is the right media ID, `isChanged` is false and no dialog is open. Then log it, set `image` to `Object.assign({}, old, {alt})` with `$e.run('document/elements/settings', {container, settings, options: {external: true}})`, and `await $e.run('document/save/update')`.
   An image inside normal post content keeps its own `alt=""`, so edit the `<img>` in `content.raw` as well as the media record.
   Before saying alt text is finished, crawl every live page and list the images still empty. Percent-encode non-Latin URLs in the crawler and treat any page it failed to read as unchecked, because those pages hide whole sets of missed images.
6. Check the live alt, visible text, title, meta and image count, then move the tab to the dashboard. Clearing the site-wide Elementor cache is a last resort and needs the user's OK. Do not name the cache as the cause until the widget's own setting has been read.

## Schema snippets

1. Find how the site already adds schema and use the same method, so the team finds it all in one place. Look for the `<!-- HFCM by 99 Robots - Snippet # N: name -->` comment around the live block. If there is none, check Elementor Custom Code (`edit.php?post_type=elementor_snippet`), then the page's own fields. Theme files come last, and editing them needs the user's OK.
2. Before adding, confirm: the page has no block of that type yet, `page-id-<id>` in the live body class matches the page chosen in the snippet, `@id` and `url` equal the live address, the phone matches the site's other schema, and each listed service is described on the page.
3. New HFCM snippet: copy the settings of an existing schema snippet (HTML, Specific Pages, Header, all devices, active) and name it `<Page> - Service Schema`. Fetch `admin.php?page=hfcm-create`, fill a `FormData` made from its form (keeps the nonce), set `data[display_on]=s_pages`, one `data[s_pages][]`, `data[snippet]` and `insert=Save`, then POST to the form's action. The response stays on the request-handler address, so it does not prove the save.
4. Verify by reading the snippet back. The snippet name is in `td.name strong` (the link text is only "Edit"), and the list shows 20 rows per page, so read every `paged=N` page. When a check fails, look at the live page and the full list before retrying, because a blind retry adds the schema twice.
5. Elementor Custom Code: change the text through `.CodeMirror` `setValue()` and `save()`, because the editor overwrites the plain textarea on submit. Assert the number of replacements first, click `#publish`, and wait for "Custom code updated".
   Structured Data plugin (SASWP): each post or product has its own custom schema box, `#saswp_custom_schema_field`, which holds the full `<script type="application/ld+json">` block. Set its value, fire `input` and `change`, confirm it, then click `#publish`. For a fix, diff the old and new JSON first and assert that only the intended fields differ.
6. Live check: exactly one block of that type, its parsed JSON equals the approved JSON, the total JSON-LD count rose by one for an addition (unchanged for an edit), and unrelated pages such as the homepage did not gain it.
   FAQ schema often needs no snippet: Elementor's nested accordion has `faq_schema: 'yes'`, and Unlimited Elements widgets have `ue_schema_enable: 'true'` (type FAQPage). Switch it on only for the accordion that holds real questions, one per page, then confirm that each question and answer in the JSON is visible on the page.
   WPCode: submit the new-snippet form (`admin.php?page=wpcode-snippet-manager&custom=1`) through `FormData`. One PHP snippet keyed by post ID can cover many pages. Keep a copy of the code in the backup folder and check every listed page plus two unlisted ones.
7. Report validator results precisely: say whether the approved block or the live page was tested. Tell the user the snippet numbers and that switching a snippet off undoes it.

## Links inside Elementor text

Edit the widget in Elementor, not the classic `#content` box: that box holds only a plain copy, and Elementor renders the page from its own data.

1. On the live page, find the sentence and its widget (`data-id` on the ancestor with `data-widget_type="text-editor.default"`). Classify every existing link to the target by its ancestors: article text, header/menu, or footer. Skip the item if the article text already links there. State the result in the announcement ("0 links in the article, 3 in the menu"), because the user will ask whether the page was already linked, and an unexplained whole-page count is an assumption.
2. In the editing tab call `Emulation.setFocusEmulationEnabled`, open `post.php?post=<id>&action=elementor`, and wait until `elementor.getContainer('<data-id>')` returns a container with a view. Confirm the document ID, status `publish`, `editor.isChanged` false, and no open dialog (autosave or lock prompt).
3. Read `container.settings.get('editor')`. Replace a longer context string that occurs exactly once, not the bare anchor, because short anchors repeat in the text. Assert that the visible text is identical before and after.
4. Log it, then run `$e.run('document/elements/settings', {container, settings: {editor: html}, options: {external: true}})` and `await $e.run('document/save/update')`. Expect `isChanged` false and status `publish`. Put several links on one page into one save.
5. Live check: the only new links in that widget are the approved ones, old links are kept, and text, title and meta are unchanged. Look at one page in a screenshot.
6. When finished, move the tab to the dashboard so no page stays locked for the team.

## Finding link text in classic-editor content

Read `content.raw` through the REST API (`context=edit`) and count the find-text there before announcing a link edit. Text copied from the displayed page can be missing from the raw content, because an inline link or tag splits the sentence. Pick a shorter fragment around the anchor that occurs exactly once in the raw content.

To add the link to a normal post (not Elementor):
1. Re-read `content.raw` just before the edit and assert it equals the backup, the fragment occurs once, and the target is not already linked in the content.
2. Wrap only the anchor, using the link markup the post already uses (for example `<a href><strong>`). Assert that the text with tags stripped is identical before and after.
3. Log the old and new fragment, then POST `{content}` to `/wp-json/wp/v2/posts/<id>` with the nonce header. This changes only the content, whereas the editor form resubmits every field.
4. Read it back (normalise line endings before comparing), confirm title, slug and status are unchanged, find the link on the live page, and confirm the target returns 200 without a redirect.

## Connection drops

If `Target.createTarget` fails with `Failed to find browser context`, attach to a tab already open on the client's domain and use same-origin `fetch('/wp-admin/', {credentials:'include'})`: it shows whether the user is signed in, and the menu and plugins, without navigating their tab. If pages time out one after another in a reused tab, open a fresh tab per page before blaming the site. If a job fails with `keepalive ping timeout`, the daemon process is still alive and still takes jobs: stop it by its process ID before starting a new one on the same folder, or the dead one picks up the next job. To open your own tab when `createTarget` is refused, call `window.open` from the attached tab with `userGesture: true`. To stop a daemon, stop only the one started for this job, because matching on the script name also ends other chats' connections.

`Session with given id not found` means the attached tab was closed. Check that the live page is unchanged, list the tabs, switch to the editing tab's session (or re-attach through the running daemon), then retry that page.

## When a save button appears to do nothing

Applies to any web editor, not only WordPress.

1. Read the saved state from the server first (re-fetch the list or record), so a retry cannot create a duplicate. The open form does not show whether the save went through.
2. Before changing how you click or type, check whether the click produced a request and read the reply: wrap the frame's `fetch` and XHR, press once, wait at least 10 seconds, then read the response body. HTTP 200 can still carry an application error, and swapping scripted clicks for real mouse input cannot fix a request the server rejects.
3. No request means an input or form problem. A request with an error reply means the server refused it: test one other approved item to separate bad content from a general refusal, then stop and report the exact message.
4. Error text can appear late, so re-read the form before calling the result unclear.
5. Leave it clean: cancel your unsaved entry, confirm the existing items are unchanged, and add a "NOT SAVED" row to the change log for each value logged before the attempt, because the earlier rows otherwise read as completed edits.

## Before/after report

When the user asks for one, build Word (to share) and Excel (with character counts) from the approved sheet and change log: old and new title and description side by side, what was wrong, live check. Cover every change type, not only metas.

The report must also let someone undo each change:
- Give each item an edit link, a "Revert to" value and, in Excel, an empty "Keep / Revert" column the user can fill in and send back.
- Separate what the live page showed from what the field held. For a field that was empty, the revert value is "Leave empty", because pasting the old displayed text back would store text that was never there.
- Save each replaced schema block as its own `.txt` file for pasting back, and put full values in Excel when Word shortens them.
- Add short undo steps per change type, plus a table of what is not done and what it waits for.

Re-read every edited page and re-scan the sitemap for duplicates first, so the summary counts are measured. Add later batches to the same files, update the summary counts, and mark the rows done in the implementation workbook. An item saved but not yet live is labelled that way, not as done; when it goes live, update that label in every file (implementation workbook, report Excel, report Word).

## Long runs

- Open with the whole list: what will be edited, in what order, how many, and what stays on hold. Number each update against the total ("Update 3 of 12") and give a done/left line when a task group ends, because a stream of single updates leaves the user asking what is happening.
- If the user interrupts to ask what you are doing, stop editing. Say whether anything is in progress, then list what is live, what is next, what is on hold and where the change log is, and ask whether to carry on.
- After the first few pages are proven, offer to list the remaining agreed pages in one message and run them in sequence. Each page is still logged, saved and checked separately, and the run stops at the first failure.
- Run a batch in a background thread and poll it, because one blocking call can exceed the tool timeout. Record each result so the stop point is known.
- At a pause, give a done/left table per section, the change log path, and the decisions still needed.
- When the user asks whether the current model is needed, answer that first, per task type: a lower model is enough for applying approved text, a stronger one suits schema, page-content edits and new copy.
