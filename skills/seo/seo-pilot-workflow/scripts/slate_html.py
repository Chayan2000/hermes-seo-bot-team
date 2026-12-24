"""Turn Contentful (Slate) rich-text editor innerHTML into clean HTML, for small edits and exact checks.

Import:
  from slate_html import ser, apply_edits, for_paste
  canon = ser(editor_inner_html)              # clean HTML of the current text
  new = apply_edits(canon, [(old, new), ...]) # each old fragment must occur exactly once
  body = for_paste(new)                       # HTML to insert in the editor
  # after saving and reloading the entry:
  assert ser(reloaded_inner_html) == new
Standard library only. Embedded entries and assets are NOT kept: if the editor has any
[data-slate-void=true] element, do not replace the whole body with this output.
"""
import html
import re
from html.parser import HTMLParser

MARKS = {"strong": "strong", "b": "strong", "em": "em", "i": "em", "u": "u", "code": "code"}
BLOCKS = ("h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "li", "table", "tbody", "tr", "td", "th", "blockquote")


class _Node:
    def __init__(self, name, attrs):
        self.name, self.attrs, self.ch = name, attrs, []

    def text(self):
        return "".join(x if isinstance(x, str) else x.text() for x in self.ch)


class _Dom(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = _Node("root", {})
        self.st = [self.root]

    def handle_starttag(self, tag, attrs):
        n = _Node(tag, dict(attrs))
        self.st[-1].ch.append(n)
        if tag not in ("br", "img", "input", "hr", "col"):
            self.st.append(n)

    def handle_endtag(self, tag):
        for i in range(len(self.st) - 1, 0, -1):
            if self.st[i].name == tag:
                del self.st[i:]
                break

    def handle_data(self, data):
        self.st[-1].ch.append(data)


def ser(editor_html):
    dom = _Dom()
    dom.feed(editor_html)

    def walk(node, marks):
        out = ""
        for c in node.ch:
            if isinstance(c, str):
                continue
            a, nm = c.attrs, c.name
            if "data-slate-string" in a:
                x = html.escape(c.text().replace("\ufeff", ""), quote=False).replace("\n", "<br>")
                for m in sorted(marks):
                    x = f"<{m}>{x}</{m}>"
                out += x
            elif "data-slate-zero-width" in a:
                continue
            elif nm in MARKS:
                out += walk(c, marks | {MARKS[nm]})
            elif nm == "a":
                out += f'<a href="{html.escape(a.get("href") or "")}">' + walk(c, marks) + "</a>"
            elif nm == "div" and a.get("data-slate-node") == "element":
                out += "<p>" + walk(c, marks) + "</p>"
            elif nm in BLOCKS:
                out += f"<{nm}>" + walk(c, marks) + f"</{nm}>"
            else:
                out += walk(c, marks)
        return out

    x = walk(dom.root, frozenset())
    for m in ("strong", "em"):
        x = x.replace(f"</{m}><{m}>", "")
    return x


def apply_edits(canon, edits):
    for old, new in edits:
        if canon.count(old) != 1:
            raise ValueError(f"found {canon.count(old)} times, expected 1: {old[:90]}")
        canon = canon.replace(old, new)
    return canon


def for_paste(canon):
    """Slate displays a trailing line break twice, so drop one per block before inserting."""
    return re.sub(r"<br>((?:</(?:strong|em|u|a)>)*</(?:p|h2|h3|h4)>)", r"\1", canon)
