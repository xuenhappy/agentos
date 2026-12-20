"""Screen vector arrows near rounded nodes in a finished PDF (optional PyMuPDF).
Geometric estimates in PDF points only. Inspect results visually when flagged.
"""
import math
import statistics
import sys
from collections import Counter

import fitz


def radius(box):
    arc = next((it for it in box["items"] if it[0] == "c"), None)
    if not arc:
        return 0
    return min(abs(arc[1].x-arc[-1].x), abs(arc[1].y-arc[-1].y))


def gap(box, arrow):
    """Use a circular corner approximation and account for both stroke widths."""
    r = box["rect"]
    rad = radius(box)
    def distance(pt):
        return math.hypot(max(0, r.x0+rad-pt.x, pt.x-r.x1+rad),
                          max(0, r.y0+rad-pt.y, pt.y-r.y1+rad)) - rad
    nearest = min(distance(p) for edge in arrow["items"] for p in edge[1:])
    return nearest - (arrow["width"]+box["width"])/2


def inspect(doc):
    hpad, vpad, gaps = [], [], []
    flagged, inside = Counter(), Counter()
    pages = set()
    for j, page in enumerate(doc, 1):
        paths = [p for p in page.get_drawings() if p["type"] == "fs"]
        boxes = [p for p in paths if len(p["items"]) == 8 and
                 9 < p["rect"].height < 90 and p["rect"].width > 14]
        if len(boxes) < 2:
            continue
        chars = [((x+u)/2, (y+v)/2, (x,y,u,v))
                 for span in page.get_texttrace() for code, _, _, (x,y,u,v) in span["chars"]
                 if not chr(code).isspace()]
        for box in boxes:
            b = box["rect"]
            text = fitz.Rect()
            for x, y, rect in chars:
                if b.x0 < x < b.x1 and b.y0 < y < b.y1:
                    text |= rect
            if not text.is_empty:
                hpad.append(b.width-text.width)
                vpad.append(b.height-text.height)
                pages.add(j)
        for a in paths:
            x = a["rect"]
            if not (1 < x.width < 8 and 1 < x.height < 8 and
                    len(a["items"]) in (3,4) and all(it[0] == "l" for it in a["items"])):
                continue
            nearby = [b for b in boxes if (x+(-8,-8,8,8)).intersects(b["rect"])]
            if not nearby:
                continue
            if any(x in b["rect"] for b in nearby):
                inside[j] += 1  # Diagram panels and state regions can enclose an arrow.
            values = [gap(b, a) for b in nearby if x not in b["rect"]]
            if values:
                g = min(values)
                gaps.append(g)
                if g < 0.75:
                    flagged[j] += 1
    print("Rounded rectangles with text:", len(hpad), "pages:", len(pages))
    print("Median combined clearance in points (x, y):", *(round(statistics.median(v),2) for v in (hpad,vpad)))
    print("P95 combined clearance in points (x, y):", *(round(sorted(v)[int((len(v)-1)*.95)],2) for v in (hpad,vpad)))
    print("Boxes exceeding 25 pt total horizontally or 10 pt vertically (separate counts):",
          sum(x>25 for x in hpad), sum(y>10 for y in vpad))
    print("Nearby polygon tips:", len(gaps), "smallest estimated gap:", round(min(gaps),2))
    print("Review below 0.75 pt by PDF page:", dict(flagged))
    print("Review contained marks by PDF page:", dict(inside))


if __name__ == "__main__":
    inspect(fitz.open(sys.argv[1] if len(sys.argv) > 1 else "build/AgentOS.pdf"))
