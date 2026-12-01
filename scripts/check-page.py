"""Validate the static garden page before testing or capture."""

import sys
from html.parser import HTMLParser
from pathlib import Path


class GardenPage(HTMLParser):
    blocked_tags = {"script", "iframe", "frame", "object", "embed", "link", "base", "form"}

    def __init__(self):
        super().__init__()
        self.tags = set()

    def handle_starttag(self, tag, attrs):
        self.tags.add(tag)
        if tag in self.blocked_tags:
            raise ValueError(f"Unexpected active element: {tag}")
        for name, _ in attrs:
            if name.startswith("on") or name == "http-equiv":
                raise ValueError(f"Unexpected active attribute: {name}")


def check(path):
    source = path.read_text(encoding="utf-8")
    parser = GardenPage()
    parser.feed(source)
    parser.close()
    if not {"html", "title", "h1", "p"}.issubset(parser.tags) or "Garden notes" not in source:
        raise ValueError("The static page must retain the Garden notes title, heading, and guidance.")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
