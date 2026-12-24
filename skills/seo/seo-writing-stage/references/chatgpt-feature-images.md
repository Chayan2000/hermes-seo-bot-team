# Blog feature images through ChatGPT in the user's Chrome

## Order of work
1. Check `og:image` on every live article, not only the ones you edited, and list all posts with no image plus those whose image shows an old title. A partial list makes the user approve the same job twice.
2. Read the project's saved prompt file, logo file and earlier finals (`05_feature-images`, `deliverables/feature-images`) and reuse the same ChatGPT chat, so the style stays the same.
3. Generate one image, compose it with `scripts/compose_feature_image.py` and look at it before running the rest.
4. Show the user only composed images. The raw image in the ChatGPT chat has no logo by design, so say that before generating, because a user watching the chat will think the logo is missing.
5. When the user asked to make AND post, post after your own check without another approval round. If they asked only for images, show them and ask once.
6. Copy finals to `deliverables/feature-images`, publish through `seo-pilot-workflow` -> `references/contentful-check.md`, look at the live page, then update the image status in every action plan.

If a run is interrupted, check the raw and final folders and the chat for finished images before generating again; the last one is often complete but not saved.

## Method

- Measure the live feature images first (download the CMS originals, e.g. images.ctfassets.net): match their exact pixel size, not a guess.
- With no saved prompt or earlier finals, put all blog-page banners on one contact sheet and take the newest post's banner as the template, because older banners on the same site can use different layouts. If the site cannot be downloaded from but a blog tab is open, draw each `document.images` item to a canvas in that tab and save `toDataURL`.
- Attach only that banner and write the prompt as "exactly the same design as the attached image": name its panels and colours (hex), give each text line with its size and colour, describe the replacement photo, ask for an empty logo corner, and forbid any other text.
- Never let ChatGPT draw the logo. Ask it to leave the logo corner empty, cut the real logo from a live image (alpha from distance to white) and paste it at the measured position with PIL. Ask in the prompt for the title to start no higher than 24% from the top, and keep a clear gap (about 3% of the width) between logo and title; the compose script moves the text block down when the gap is smaller. A tight gap reads as a mistake.
- When the raw image has the same pixel size and background as the template banner, skip the compose script: crop the logo rectangle from the template and paste it at the same coordinates, which keeps the exact position without cutting out alpha. In Hermes, run PIL work through `execute_code`; the terminal guard can refuse a command that names an image over 1 MiB.
- Drive chatgpt.com through the persistent CDP daemon (seo-pilot-workflow scripts). Attach the references with DOM.setFileInputFiles on `input[type=file][accept='image/*'][multiple]`, type with Input.insertText into `.ProseMirror`, send with the button whose aria-label is `Send`.
- Work in your own ChatGPT tab (`window.open` from an open chatgpt.com tab), not the user's.
- Start a new image from `https://chatgpt.com/images`, not from a new chat on the home page: the home page restores the last unsent draft, while the Images page has its own message box. Do not use a temporary chat: it cannot generate images.
- Read the message box before typing. Never clear, send or overwrite text you did not write: it is the user's unsent draft. If the box on the Images page, or in the chat you are reusing, holds such text, leave it and ask the user. Clear only your own leftover prompt (execCommand selectAll + delete), and assert the prompt appears exactly once before sending, or two prompts go out together and you get the old image.
- The result is an `img` with alt starting `Generated image` (blob: URL): fetch the blob inside the page, return base64, save it. Generation takes 1-4 minutes; run it in the background instead of blocking one long call.
- Check every word on each image with vision (zoom on the title); AI fonts can turn I into 1. Regenerate rather than edit text.
