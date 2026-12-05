"""Turns HTML fields from source APIs into plain text, keeping paragraph breaks for the splitter."""
from __future__ import annotations

import re
from html.parser import HTMLParser

# Tags that end a block of text; each becomes a paragraph break.
_BLOCK_TAGS = frozenset({"p", "div", "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "table", "blockquote"})


class _TextCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)   # turns &amp; and &#8217; into real characters
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag == "br":
            self.parts.append("\n")
        elif tag in _BLOCK_TAGS:
            self.parts.append("\n\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in _BLOCK_TAGS:
            self.parts.append("\n\n")

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def html_to_text(html: str | None) -> str:
    """Plain text with tags removed; blocks become blank-line-separated paragraphs."""
    if not html:
        return ""
    collector = _TextCollector()
    collector.feed(html)
    collector.close()
    text = "".join(collector.parts)
    text = re.sub(r"[ \t\r\f\v]+", " ", text)          # runs of spaces and tabs become one space
    text = re.sub(r" *\n *", "\n", text)               # no spaces around line breaks
    text = re.sub(r"\n{3,}", "\n\n", text)             # at most one blank line between paragraphs
    return text.strip()