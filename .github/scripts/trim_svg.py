#!/usr/bin/env python3
"""
Strip the radar chart, the language pie/donut legend, and the bottom
stats row (contribution count, star count, fork count, date range) out
of the SVG produced by yoshi389111/github-profile-3d-contrib, leaving
just the 3D bar graph. The upstream action has no setting to omit these
sections, so this runs as a workflow step right after generation.
"""
import re
import sys


def strip_balanced_group(content: str, opening_tag: str) -> str:
    """Remove one top-level <g ...>...</g> element whose exact opening
    tag is given, tracking nested <g> depth to find its matching close."""
    open_tag_start = content.index(opening_tag)
    depth = 0
    for m in re.finditer(r"<g\b[^>]*>|</g>", content[open_tag_start:]):
        tag = m.group()
        depth += 1 if tag.startswith("<g") else -1
        if depth == 0:
            end = open_tag_start + m.end()
            return content[:open_tag_start] + content[end:]
    raise ValueError(f"unbalanced <g> starting at tag {opening_tag!r}")


def main(path: str) -> None:
    with open(path, encoding="utf-8") as f:
        svg = f.read()

    # Radar chart (Commit/Repo/Issue/PullReq/Review pentagon), top right.
    svg = strip_balanced_group(svg, '<g transform="translate(980, 284.5)">')

    # Language pie/donut + its legend ("Dockerfile", "other", ...), bottom left.
    svg = strip_balanced_group(svg, '<g transform="translate(40, 520)">')

    # Star icon + count.
    svg = re.sub(
        r'<g transform="translate\(608, 802\), scale\(2\)">.*?</g>'
        r'<text[^>]*>\d+<title>\d+</title></text>',
        "",
        svg,
        count=1,
        flags=re.S,
    )
    # Fork icon + count.
    svg = re.sub(
        r'<g transform="translate\(736, 802\), scale\(2\)">.*?</g>'
        r'<text[^>]*>\d+<title>\d+</title></text>',
        "",
        svg,
        count=1,
        flags=re.S,
    )
    # Date range text, top right.
    svg = re.sub(
        r'<text[^>]*text-anchor="end" class="fill-weak">\d{4}-\d{2}-\d{2} / \d{4}-\d{2}-\d{2}</text>',
        "",
        svg,
        count=1,
    )

    # Clarify the count label: it's contributions in the last year, not
    # all-time, since the upstream action only ever queries one year back.
    if ">contributions<" not in svg:
        raise ValueError("expected literal not found: '>contributions<'")
    svg = svg.replace(">contributions<", ">contributions this year<", 1)

    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    for svg_path in sys.argv[1:]:
        main(svg_path)
