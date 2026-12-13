from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
HTML_FILE = ROOT / "frontend" / "index.html"


class DocumentInspector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.references = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        element_id = attributes.get("id")
        if element_id:
            if element_id in self.ids:
                self.errors.append(f"Duplicate id: {element_id}")
            self.ids.add(element_id)

        for attribute in ("href", "src"):
            value = attributes.get(attribute)
            if value:
                self.references.append((tag, attribute, value))


def main():
    if not HTML_FILE.is_file():
        raise SystemExit(f"Missing CV page: {HTML_FILE}")

    inspector = DocumentInspector()
    inspector.feed(HTML_FILE.read_text(encoding="utf-8"))

    for tag, attribute, value in inspector.references:
        parsed = urlparse(value)
        if parsed.scheme or value.startswith("//"):
            continue
        if value.startswith("#"):
            target = value[1:]
            if target and target not in inspector.ids:
                inspector.errors.append(f"Broken page anchor: {value}")
            continue
        if parsed.path:
            local_file = (HTML_FILE.parent / parsed.path).resolve()
            if not local_file.is_file():
                inspector.errors.append(
                    f"Missing local {attribute} on <{tag}>: {value}"
                )

    if inspector.errors:
        for error in inspector.errors:
            print(f"FAIL: {error}")
        raise SystemExit(1)

    print(
        f"PASS: {len(inspector.ids)} unique IDs and "
        f"{len(inspector.references)} local/external references inspected."
    )


if __name__ == "__main__":
    main()
