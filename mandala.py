"""Hash Mandala: every file has its own mandala.

The SHA-256 fingerprint of a file decides every petal, ring and colour. Change
a single letter and the whole picture changes, so two people can compare a file
by looking at it.

    python mandala.py photo.jpg
    python mandala.py --text "hello" -o hello.svg

Developed by Anuz Yadav, https://www.instagram.com/anuzz_yadu
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from math import cos, pi, sin
from pathlib import Path

SIZE = 1000
FOLDS = (12, 16, 20, 24)

# (ground, line, five fills), after the mineral colours of thangka painting.
PALETTES = (
    ("#7c1f1a", "#f2c14e", ("#d8432f", "#f2c14e", "#1f6f78", "#f7e7c6", "#244a86")),
    ("#14315c", "#f0c35a", ("#2f6db5", "#e4572e", "#f0c35a", "#f5ead0", "#2e8b6f")),
    ("#0f4a40", "#f3cf72", ("#2f9270", "#d9432f", "#f3cf72", "#f8eed8", "#1d3f73")),
    ("#e9c46a", "#5a1a12", ("#c8372d", "#1f5fa8", "#2a7f62", "#fbf1d9", "#5a1a12")),
    ("#f3e6cb", "#7a1f16", ("#cf3a2b", "#1e5a9c", "#e0a526", "#2c7d5f", "#7a1f16")),
    ("#2b1638", "#f1b94a", ("#8d3b8f", "#e0483a", "#f1b94a", "#f6e6cd", "#2a7a8c")),
)


class Bits:
    """Hands out the digest a few bits at a time, stretching it if it runs dry."""

    def __init__(self, digest: bytes):
        self.digest, self.round = digest, 0
        self.pool, self.left = int.from_bytes(digest, "big"), len(digest) * 8

    def take(self, count: int) -> int:
        while self.left < count:
            self.round += 1
            more = hashlib.sha256(self.digest + bytes([self.round])).digest()
            self.pool, self.left = self.pool << 256 | int.from_bytes(more, "big"), self.left + 256
        self.left -= count
        value = self.pool >> self.left
        self.pool &= (1 << self.left) - 1
        return value


def fingerprint(stream) -> bytes:
    """SHA-256 of an open binary file, read in pieces so size does not matter."""
    digest = hashlib.sha256()
    while piece := stream.read(1 << 20):
        digest.update(piece)
    return digest.digest()


def at(radius: float, turn: float) -> str:
    """A point, by distance from the centre and share of a full turn."""
    angle = 2 * pi * turn - pi / 2
    return f"{radius * cos(angle):.1f} {radius * sin(angle):.1f}"


def petal(inner: float, outer: float, wide: float) -> str:
    bulge = inner + (outer - inner) * 0.55
    return (f"M{at(inner, 0)}C{at(bulge, -wide * 0.6)} {at(bulge, -wide * 0.5)} {at(outer, 0)}"
            f"C{at(bulge, wide * 0.5)} {at(bulge, wide * 0.6)} {at(inner, 0)}z")


def flame(inner: float, outer: float, wide: float) -> str:
    middle = (inner + outer) / 2
    return (f"M{at(inner, -wide / 2)}Q{at(middle, -wide)} {at(outer, wide * 0.35)}"
            f"Q{at(middle, wide * 0.2)} {at(inner, wide / 2)}z")


def step(inner: float, outer: float, wide: float) -> str:
    edges = [(inner, 0.5), (inner + (outer - inner) * 0.4, 0.5), (inner + (outer - inner) * 0.4, 0.32),
             (inner + (outer - inner) * 0.7, 0.32), (inner + (outer - inner) * 0.7, 0.15), (outer, 0.15)]
    points = [at(r, -w * wide) for r, w in edges] + [at(r, w * wide) for r, w in reversed(edges)]
    return "M" + "L".join(points) + "z"


def bead(inner: float, outer: float, wide: float) -> str:
    radius = min((outer - inner) / 2.4, (inner + outer) / 2 * 2 * pi * wide / 2.4)
    y = -(inner + outer) / 2
    return f"M{-radius:.1f} {y:.1f}a{radius:.1f} {radius:.1f} 0 1 0 {2 * radius:.1f} 0a{radius:.1f} {radius:.1f} 0 1 0 {-2 * radius:.1f} 0z"


def triangle(inner: float, outer: float, wide: float) -> str:
    return f"M{at(inner, -wide / 2)}L{at(outer, 0)}L{at(inner, wide / 2)}z"


SHAPES = (petal, flame, step, bead, triangle, petal, petal, bead)


def mandala(digest: bytes) -> str:
    """Draws a digest as an SVG document. The same digest always gives the same text."""
    bits = Bits(digest)
    ground, line, fills = PALETTES[bits.take(8) % len(PALETTES)]
    folds = FOLDS[bits.take(2)]
    art = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-500 -500 {SIZE} {SIZE}" role="img">',
        f"<title>Mandala of {digest.hex()}</title>",
        "<!-- Hash Mandala, developed by Anuz Yadav, https://www.instagram.com/anuzz_yadu -->",
        f'<rect x="-500" y="-500" width="{SIZE}" height="{SIZE}" fill="{ground}"/>',
        f'<g stroke="{line}" stroke-width="2.5" stroke-linejoin="round">',
    ]
    # Rings are drawn from the outside in, so each one tucks under the next.
    edges = [62.0]
    while len(edges) < 9:
        edges.append(edges[-1] + 34 + bits.take(4) * 1.6)
    stretch = 470 / edges[-1]
    edges = [edge * stretch for edge in edges]
    for ring in range(len(edges) - 1, 0, -1):
        inner, outer = edges[ring - 1], edges[ring]
        count = folds * (2 if ring > 4 and bits.take(1) else 1)
        shape = SHAPES[bits.take(3)]
        first = bits.take(4) % 5
        second = (first + 1 + bits.take(4) % 4) % 5
        back = (second + 1 + bits.take(4) % 3) % 5
        offset = 0.5 / count if bits.take(1) else 0.0
        art.append(f'<circle r="{outer:.1f}" fill="{fills[back] if bits.take(1) else ground}"/>')
        layers = [(shape(inner * 0.96, outer * 0.985, 1 / count), fills[first], offset)]
        height = outer - inner
        layers.append((SHAPES[bits.take(3)](inner + height * 0.18, inner + height * 0.68, 0.55 / count), fills[second], offset))
        if bits.take(1):
            layers.append((bead(outer - height * 0.3, outer - height * 0.06, 0.4 / count), line, offset + 0.5 / count))
        for path, fill, shift in layers:
            art.append(f'<g fill="{fill}">' + "".join(
                f'<path transform="rotate({360 * (n / count + shift):.3f})" d="{path}"/>' for n in range(count)) + "</g>")
    core = fills[bits.take(4) % 5]
    art.append(f'<circle r="{edges[0]:.1f}" fill="{core}"/>')
    lotus = petal(4, edges[0] * 0.94, 1 / 8)
    art.append(f'<g fill="{ground}">' + "".join(f'<path transform="rotate({n * 45})" d="{lotus}"/>' for n in range(8)) + "</g>")
    art.append(f'<circle r="{edges[0] * 0.22:.1f}" fill="{line}"/></g></svg>\n')
    return "\n".join(art)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mandala", description="Draw the mandala of a file or a piece of text.")
    parser.add_argument("file", nargs="?", help="file to draw, or - for standard input")
    parser.add_argument("-t", "--text", help="draw this text instead of a file")
    parser.add_argument("-o", "--output", help="where to save the picture (default: NAME.mandala.svg)")
    args = parser.parse_args(argv)
    if (args.file is None) == (args.text is None):
        parser.error("give a file or --text, one of the two")
    try:
        if args.text is not None:
            digest, name = hashlib.sha256(args.text.encode()).digest(), "text"
        elif args.file == "-":
            digest, name = fingerprint(sys.stdin.buffer), "input"
        else:
            with open(args.file, "rb") as stream:
                digest, name = fingerprint(stream), Path(args.file).name
        output = Path(args.output or f"{name}.mandala.svg")
        output.write_text(mandala(digest), encoding="utf-8")
    except OSError as error:
        print(f"mandala: {error.strerror}: {error.filename}", file=sys.stderr)
        return 1
    print(f"{digest.hex()}\nSaved {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
