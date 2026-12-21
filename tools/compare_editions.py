"""Check the order and printed body text of the 189 chapters across editions.

Run after make release. The chapter text excludes page headers and footers,
volume introductions, front matter and appendices. This compares text, not
the mathematical meaning or graphic layout of a page.
"""
from pathlib import Path
import re
import unicodedata

import fitz


def chapters(name):
    with fitz.open(Path("build") / (name + ".pdf")) as doc:
        toc = doc.get_toc() + [(0, "", len(doc) + 1)]
        for (_, label, start), (_, _, end) in zip(toc, toc[1:]):
            match = re.match(r"第\s*(\d+A?)\s*章", label)
            if match:
                assert 1 <= start < end <= len(doc) + 1
                pages = (doc[i].get_text(clip=fitz.Rect(0, 59, 595, 785))
                         for i in range(start - 1, end - 1))
                yield match[1], unicodedata.normalize("NFKC", "".join("".join(pages).split()))


def compare(reference, other):
    assert [k for k, _ in reference] == [k for k, _ in other]
    for (key, a), (_, b) in zip(reference, other):
        if not a or a != b:
            pos = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y),
                       min(len(a), len(b)))
            raise ValueError((key, pos, a[pos:pos+36], b[pos:pos+36]))
    print(len(other), "章的印刷文字序列一致", flush=True)


def main():
    reference = list(chapters("first"))
    assert len(reference) == 189
    parts = [row for name in ("epistemology", "part2", "part3", "part4")
             for row in chapters(name)]
    compare(reference, parts)
    compare(reference, list(chapters("AgentOS")))


if __name__ == "__main__":
    main()
