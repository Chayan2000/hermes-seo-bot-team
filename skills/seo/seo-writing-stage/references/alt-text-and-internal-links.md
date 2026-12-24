# Alt text and internal links: implementation-ready document

Default output is one landscape Word file someone can work through in the CMS without asking questions. Nothing is changed on the site unless the user asks for it. For links between a site's own blogs, use "Blog-to-blog link audit" below, which delivers a workbook.

## Collect once

1. Fetch every sitemap URL (posts, pages, products, categories) and save the HTML. Crawl with about 4 workers and retries.
2. On WordPress, page through `/wp-json/wp/v2/media?per_page=100&_fields=id,alt_text,source_url,title` for media IDs and stored alt text.

## Alt text

1. Parse `<img>` tags with empty or missing `alt`. For lazy-loaded images read `data-src` / `data-large_image` before `src`, because `src` holds a placeholder. Strip the `-300x300` size suffix and match to the media library.
2. Choose images shown on the month's priority pages that match a library ID and have a blank `alt_text`. Skip unmatched files (often converted copies), because the implementer cannot find them in the library.
3. Look at every image (contact sheet, then a larger view) before writing. File names and product titles are unreliable, and a wrong description is worse than none.
4. Describe what is visible: item, colour or material, setting. Keep it under 125 characters, with no city or keyword the picture does not show, and make each one unique.
5. For staff portraits, take the name and role from the caption beside the photo on the page, never from the face, and follow the alt format the other portraits already use. Row: thumbnail, linked file name, media ID, alt text to paste, page showing it, done box.
6. Save the full list of images without alt text as CSV, and quote library files and displayed files as separate counts because they overlap.

## Internal links

1. Take the target pages from the plan. Confirm each returns 200 without a redirect and is its own canonical. When two URLs serve one category, link to the canonical and tell the user which address the content belongs on.
2. Count only links inside body paragraphs. Menu, sidebar, breadcrumb and related-post links make every page look already linked. Record both counts per row (in article / in menu or footer) so the user can see that the link is not a duplicate.
3. Choose source paragraphs that mention the topic, on pages with no body link to that target. Cover every target at least once and favour those with the fewest body links.
4. Prefer wording already on the page. Where none fits, add one short sentence that is true of the target page's actual products, and label it "New sentence".
5. Do not force an anchor whose meaning differs from the target ("garden furniture" for an indoor chair range).
6. Take the find-text as it displays on the page. Joined text extraction glues a card heading to its paragraph ("ServicesExpert"), and nobody can search for that string.
7. List body links that pass through a redirect (old slugs, `/contact/`, non-www) in a separate table: page, anchor, current link, final URL.
8. Assert in code: the find-text appears in exactly one paragraph, the anchor is not already linked, and the replacement equals the original when no sentence is added.
9. Row: page to edit, find this text, replace with (anchor hyperlinked), link to, done box.

## Blog-to-blog link audit ("find internal linking opportunities")

Use when the user asks for opportunities across the existing blogs. Report first; add the links only after the user picks which ones.
1. Fetch every article and main page from the sitemap. Build the in and out link map from body links, and list the articles that get no link from another article, plus main pages that link to no article.
2. For each article, search its unlinked paragraphs and list items for the topics of the articles it does not link to yet. Ignore footer text, which mentions the brand on every page.
3. Give priority to targets with no incoming links, and to links from the articles with the most Search Console clicks to the order pages. Where such an article names a place that has its own page, link that name to it.
4. Do not force a link to reach a number. If an article has only one natural source, say so.
5. Deliver one workbook, with the same tabs in the action plan: links between blogs (priority, blog, target, words to link, current sentence, change, why, status), links from main pages (section, blog, where to edit), and link counts before and after.
6. Reply with the count by priority, the articles with no links, how many changes add a sentence, and a one-word choice such as "go" for High and Medium or "all".
7. To add them, build the new body from the exact live source: wrap the anchor inside its own paragraph and assert that no other text changed, the anchor is not inside a link, and no tag falls inside it. Then follow `seo-pilot-workflow` -> `references/contentful-check.md`, or the WordPress reference for a WordPress site.
8. Afterwards recrawl all articles, confirm every planned link and target status, mark the rows live, and replace the forecast counts with measured ones.

## Finish

- Add short "before you start" and "after the changes" notes: canonical choice, new sentences to approve, clear cache, click-test links, log the work.
- Render to PDF and look at every page before delivering.
- Reply with what is in the file, decisions needed first, the larger gap found, paths, and the next task group.
