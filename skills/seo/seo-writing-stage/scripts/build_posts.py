"""Build paste-ready .docx, HTML body and Article+FAQPage JSON-LD for each blog post .md.
Usage: python build_posts.py <posts_dir> <out_dir> [site_root] [org_name] [--lang en-GB] [--update]
--lang: language of the posts for the schema (default en).
--update: the .md files replace existing live articles (labels say keep the URL and image).

Input .md format: YAML-ish front matter (title, meta_description, summary_line, slug,
primary_keyword, author, hero_image_alt; one `key: "value"` per line), then the body:
# H1, ## H2, ### H3, `- ` bullets, `1. ` lists, pipe tables, [text](url) links,
**bold**, *italic*, and an FAQ section headed `## Frequently Asked Questions (FAQs)` with
each item as `**1. Question?**` on one line and the answer on the next line.
Outputs per post: <slug>.docx (CMS field table + body + schema), <slug>-body.html, <slug>-schema.html.
"""
import re, json, sys, os, glob, html
from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

UPDATE = "--update" in sys.argv
sys.argv = [a for a in sys.argv if a != "--update"]
LANG = "en"
if "--lang" in sys.argv:
    i = sys.argv.index("--lang"); LANG = sys.argv[i + 1]; del sys.argv[i:i + 2]
BANNER = "PASTE-READY UPDATE OF AN EXISTING ARTICLE (replace the full text, keep the same URL)" if UPDATE else "PASTE-READY BLOG POST"
SRC, OUT = sys.argv[1], sys.argv[2]
SITE = sys.argv[3] if len(sys.argv) > 3 else "https://example.com"
ORG_NAME = sys.argv[4] if len(sys.argv) > 4 else "Example"
os.makedirs(OUT, exist_ok=True)
ORG = {"@type": "Organization", "name": ORG_NAME, "url": SITE + "/"}

def front(md):
    _, fm, body = md.split("---", 2)
    meta = {}
    for line in fm.strip().splitlines():
        k, v = line.split(":", 1); meta[k.strip()] = v.strip().strip('"')
    return meta, body.strip()

def add_hyperlink(par, url, text, bold=False):
    r_id = par.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), r_id)
    r = OxmlElement("w:r"); rpr = OxmlElement("w:rPr")
    c = OxmlElement("w:color"); c.set(qn("w:val"), "0563C1"); rpr.append(c)
    u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rpr.append(u)
    if bold:
        rpr.append(OxmlElement("w:b"))
    r.append(rpr); t = OxmlElement("w:t"); t.text = text; t.set(qn("xml:space"), "preserve"); r.append(t); h.append(r)
    par._p.append(h)

TOKEN = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|\[[^\]]+\]\([^)]+\))")
def inline(par, text, base_bold=False):
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**"):
            inner = part[2:-2]
            if TOKEN.search(inner):
                inline(par, inner, True)
            else:
                par.add_run(inner).bold = True
        elif part.startswith("[") and "](" in part:
            t, u = re.match(r"\[([^\]]+)\]\(([^)]+)\)", part).groups()
            add_hyperlink(par, u, t, base_bold)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            r = par.add_run(part[1:-1]); r.italic = True; r.bold = base_bold
        else:
            r = par.add_run(part); r.bold = base_bold

def hin(text):
    t = html.escape(text, quote=False)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    return re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", t)

def faqs(body):
    if "## Frequently Asked Questions (FAQs)" not in body:
        return []
    sec = body.split("## Frequently Asked Questions (FAQs)", 1)[1].split("\n## ", 1)[0]
    return [(m.group(1).strip(), re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", m.group(2).strip()))
            for m in re.finditer(r"\*\*\d+\.\s*(.+?)\*\*\n(.+?)(?=\n\n|\Z)", sec, re.S)]

LIST = r"^(#|\||- |\d+\. )"
for f in sorted(glob.glob(os.path.join(SRC, "*.md"))):
    slug = os.path.basename(f)[:-3]
    meta, body = front(open(f, encoding="utf-8").read())
    url = SITE + meta["slug"]
    art = {"@context": "https://schema.org", "@type": "Article", "headline": meta["title"].split(" | ")[0],
           "description": meta["meta_description"], "mainEntityOfPage": {"@type": "WebPage", "@id": url},
           "author": ORG, "publisher": ORG, "inLanguage": LANG}
    fq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs(body)]}
    ld = "".join('<script type="application/ld+json">\n' + json.dumps(x, indent=2, ensure_ascii=False) + "\n</script>\n" for x in ((art, fq) if fq["mainEntity"] else (art,)))
    open(os.path.join(OUT, slug + "-schema.html"), "w", encoding="utf-8").write(ld)

    doc = Document(); doc.styles["Normal"].font.name = "Calibri"; doc.styles["Normal"].font.size = Pt(11)
    r = doc.add_paragraph().add_run(BANNER + " | prepared by seo-pilot (report only, not published)"); r.bold = True; r.font.color.rgb = RGBColor(0x80, 0, 0)
    t = doc.add_table(rows=0, cols=2); t.style = "Table Grid"
    for k, lab in [("title", "SEO title (title tag)"), ("meta_description", "Meta description"), ("summary_line", "Summary line under H1"),
                   ("slug", "URL (do not change)" if UPDATE else "URL slug"), ("primary_keyword", "Primary keyword"), ("author", "Byline"),
                   ("hero_image_alt", "Hero image alt text (keep the current image)" if UPDATE else "Hero image alt text")]:
        row = t.add_row().cells; row[0].text = lab; row[1].text = meta.get(k, "") + (f"  ({len(meta[k])} characters)" if k in ("title", "meta_description") else "")
    doc.add_paragraph()
    lines = body.splitlines(); i = 0; hp = []
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln:
            i += 1; continue
        m = re.match(r"^(#{1,3}) (.*)", ln)
        if m:
            lvl = len(m.group(1)); doc.add_heading(m.group(2), lvl); hp.append(f"<h{lvl}>{hin(m.group(2))}</h{lvl}>")
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells if c):
                    rows.append(cells)
                i += 1
            tb = doc.add_table(rows=len(rows), cols=len(rows[0])); tb.style = "Table Grid"; h = ["<table>"]
            for ri, rw in enumerate(rows):
                tag = "th" if ri == 0 else "td"
                h.append("<tr>" + "".join(f"<{tag}>{hin(c)}</{tag}>" for c in rw) + "</tr>")
                for ci, c in enumerate(rw):
                    inline(tb.rows[ri].cells[ci].paragraphs[0], c, ri == 0)
            hp.append("\n".join(h + ["</table>"])); doc.add_paragraph(); continue
        elif ln.startswith("- ") or re.match(r"^\d+\. ", ln):
            num = not ln.startswith("- "); h = ["<ol>" if num else "<ul>"]
            if num:  # new numbering instance per list, otherwise Word continues the count from the previous list
                nb = doc.part.numbering_part.element
                sid = doc.styles["List Number"].element.pPr.numPr.numId.val
                absid = [x for x in nb.findall(qn("w:num")) if int(x.get(qn("w:numId"))) == sid][0].find(qn("w:abstractNumId")).get(qn("w:val"))
                inst = nb.add_num(int(absid)); inst.add_lvlOverride(ilvl=0).add_startOverride(1)
            while i < len(lines) and (re.match(r"^\d+\. ", lines[i]) if num else lines[i].startswith("- ")):
                txt = re.sub(r"^(\d+\. |- )", "", lines[i]); par = doc.add_paragraph(style="List Number" if num else "List Bullet")
                if num:
                    np = par._p.get_or_add_pPr().get_or_add_numPr(); np.get_or_add_ilvl().val = 0; np.get_or_add_numId().val = inst.numId
                inline(par, txt)
                h.append(f"<li>{hin(txt)}</li>"); i += 1
            hp.append("\n".join(h + ["</ol>" if num else "</ul>"])); continue
        elif ln.startswith("**") and i + 1 < len(lines) and lines[i + 1].strip() and not re.match(LIST + r"|^\*\*", lines[i + 1]):
            inline(doc.add_paragraph(), ln); hp.append(f"<p>{hin(ln)}</p>")
            i += 1; inline(doc.add_paragraph(), lines[i].rstrip()); hp.append(f"<p>{hin(lines[i].rstrip())}</p>")
        else:
            buf = [ln]
            while i + 1 < len(lines) and lines[i + 1].strip() and not re.match(LIST, lines[i + 1]):
                i += 1; buf.append(lines[i].rstrip())
            txt = " ".join(buf); inline(doc.add_paragraph(), txt); hp.append(f"<p>{hin(txt)}</p>")
        i += 1
    doc.add_page_break(); doc.add_heading("Schema for the page head (Article + FAQPage JSON-LD)", 2)
    r = doc.add_paragraph().add_run(ld); r.font.name = "Consolas"; r.font.size = Pt(8)
    doc.save(os.path.join(OUT, slug + ".docx"))
    open(os.path.join(OUT, slug + "-body.html"), "w", encoding="utf-8").write("\n".join(hp) + "\n")
    print(slug, "faqs:", len(fq["mainEntity"]), "html blocks:", len(hp))
