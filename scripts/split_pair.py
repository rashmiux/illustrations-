#!/usr/bin/env python3
"""Split a side-by-side 'regular | duotone' SVG into two clean SVGs.

usage: split_pair.py IN.svg OUT_REGULAR.svg OUT_DUOTONE.svg
Layout is detected from the root width/height:
  1376x596  -> Club cards: cells at (48,48) and (728,48), 600x500 each
  96x48     -> Icons: cells at (0,0) and (48,0), 48x48 each
"""
import re
import sys
from lxml import etree

NS = "http://www.w3.org/2000/svg"
NUM = re.compile(r"-?\d*\.?\d+(?:e-?\d+)?")


def first_x(el):
    """Rough x position of an element, enough to tell left cell from right."""
    tr = el.get("transform", "")
    m = re.search(r"translate\(\s*(" + NUM.pattern + ")", tr)
    tx = float(m.group(1)) if m else 0.0
    mm = re.search(r"matrix\(([^)]*)\)", tr)
    if mm:
        a = [float(v) for v in NUM.findall(mm.group(1))]
        if len(a) == 6:
            tx = a[4]
    for attr in ("d", "points"):
        v = el.get(attr)
        if v:
            n = NUM.findall(v)
            if n:
                return float(n[0]) + tx
    for attr in ("cx", "x", "x1"):
        v = el.get(attr)
        if v is not None:
            return float(v) + tx
    if el.get("width") is not None:  # rect with no x
        return tx
    for child in el:
        x = first_x(child)
        if x is not None:
            return x + tx
    return None


def main(src, out_reg, out_duo):
    tree = etree.parse(src)
    root = tree.getroot()
    w, h = float(root.get("width")), float(root.get("height"))
    if (w, h) == (1376, 596):
        cells, size, split = [(48, 48), (728, 48)], (600, 500), 688
    elif (w, h) == (1776, 596):
        cells, size, split = [(48, 48), (928, 48)], (800, 500), 888
    elif (w, h) == (96, 48):
        cells, size, split = [(0, 0), (48, 0)], (48, 48), 48
    else:
        sys.exit(f"unknown layout {w}x{h} in {src}")

    left, right, shared = [], [], []
    for el in root:
        if not isinstance(el.tag, str):
            continue
        tag = etree.QName(el).localname
        if tag in ("defs", "mask", "clipPath", "linearGradient", "pattern"):
            shared.append(el)
            continue
        x = first_x(el)
        if x is None:
            shared.append(el)
        elif x < split:
            left.append(el)
        else:
            right.append(el)

    for out, els, (ox, oy) in ((out_reg, left, cells[0]), (out_duo, right, cells[1])):
        svg = etree.Element(f"{{{NS}}}svg", nsmap={None: NS})
        svg.set("width", str(size[0]))
        svg.set("height", str(size[1]))
        svg.set("viewBox", f"0 0 {size[0]} {size[1]}")
        svg.set("fill", "none")
        g = etree.SubElement(svg, f"{{{NS}}}g")
        g.set("transform", f"translate({-ox} {-oy})")
        used_ids = set()
        for el in els:
            for v in el.attrib.values():
                used_ids.update(re.findall(r"url\(#([^)]+)\)", v))
            for d in el.iter():
                for v in d.attrib.values():
                    used_ids.update(re.findall(r"url\(#([^)]+)\)", v))
        for el in shared:
            if el.get("id") is None or el.get("id") in used_ids or etree.QName(el).localname == "defs":
                g.append(etree.fromstring(etree.tostring(el)))
        for el in els:
            g.append(etree.fromstring(etree.tostring(el)))
        etree.ElementTree(svg).write(out, xml_declaration=False, encoding="utf-8", pretty_print=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
