"""Draws the README's link pills, stack panel and project cards as SVG.

Edit the lists below, then run: python3 scripts/draw.py
"""

import base64
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
FONT = "ui-sans-serif, system-ui, -apple-system, Segoe UI, Helvetica, Arial, sans-serif"
THEMES = {
    "dark": dict(card="#09090b", line="#27272a", chip="#18181b", text="#e4e4e7", soft="#a1a1aa", accent="#34d399"),
    "light": dict(card="#ffffff", line="#e4e4e7", chip="#f4f4f5", text="#27272a", soft="#52525b", accent="#047857"),
}
STACK = [
    ("Mobile & web", ["TypeScript", "React", "React Native", "Expo", "Next.js"]),
    ("Backend & data", ["Java 21", "Spring Boot", "Hono", "Fastify", "PostgreSQL", "MySQL"]),
    ("Delivery & testing", ["Cloudflare Workers", "Jenkins", "JUnit", "Cucumber"]),
]
LINKS = ["Portfolio", "LinkedIn", "Bluesky"]
# Each group is one row of cards, and its cards share a height.
CARDS = [
    [
        ("trainbase", "trainbase.webp", "Trainbase",
         "A marketplace for personal trainers in Poland, live on Android and iOS. "
         "Clients book and pay. Trainers get their schedule and weekly payouts.",
         "React Native · Expo · Hono · Cloudflare · PostgreSQL"),
        ("bfa", "bfa.webp", "BFA",
         "A knowledge base for anglers, starting in Poland. My \"something BIG\" project, still in progress.",
         "React Native · Expo · Fastify · PostgreSQL"),
        ("full-framework", "ff.svg", "Full Framework",
         "One workflow for Claude Code, Codex, GitHub Copilot and Antigravity. "
         "Permissions and private notes stay separate on each machine.",
         "Python · Markdown · macOS"),
    ],
    [
        ("chess-review", "chess-review.svg", "Chess Review",
         "Game review for chess.com players. Stockfish runs in your browser.",
         "TypeScript · React · Stockfish"),
        ("hidden-icons", "hidden-icons.svg", "Hidden Icons",
         "Hides menu bar icons on macOS. Small, and it asks for no permissions.",
         "Swift · AppKit"),
        ("emoji-picker", "emoji-picker.webp", "Emoji Picker",
         "Replaces the macOS emoji picker. Press §, search, paste.",
         "Swift · SwiftUI"),
    ],
]


def text_width(text, size):
    narrow, wide = "iIjl.,' ", "MWmw"
    units = sum(0.3 if c in narrow else 0.86 if c in wide else 0.66 if c.isupper() else 0.55 for c in text)
    return round(units * size)


def wrap(text, size, width):
    lines = []
    for word in text.split():
        if lines and text_width(f"{lines[-1]} {word}", size) <= width:
            lines[-1] += f" {word}"
        else:
            lines.append(word)
    return lines


def svg(width, height, label, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
        f'height="{height}" role="img" aria-label="{escape(label, {'"': '&quot;'})}">\n'
        f'<g font-family="{FONT}">\n{body}\n</g>\n</svg>\n'
    )


def chip(x, y, label, theme, size=15, height=34, arrow=False):
    inner = text_width(label, size)
    width = inner + 30 + (18 if arrow else 0)
    baseline = f"{y + height / 2 + size * 0.36:.1f}"
    parts = [
        f'<rect x="{x}.5" y="{y}.5" width="{width}" height="{height}" rx="{height / 2}" '
        f'fill="{theme["chip"]}" stroke="{theme["line"]}"/>',
        f'<text x="{x + 15}" y="{baseline}" font-size="{size}" font-weight="500" '
        f'textLength="{inner}" lengthAdjust="spacingAndGlyphs" fill="{theme["text"]}">{escape(label)}</text>',
    ]
    if arrow:
        parts.append(f'<text x="{x + 21 + inner}" y="{baseline}" font-size="{size}" fill="{theme["accent"]}">\u2197</text>')
    return "".join(parts), width


def panel(theme, width, label_column):
    """One row per group. A label column of 0 puts each label above its chips."""
    pad, gap, chip_height = 24, 8, 34
    body, y = [], pad
    for index, (name, items) in enumerate(STACK):
        if index:
            body.append(f'<path d="M{pad} {y - 9}.5H{width - pad}" stroke="{theme["line"]}"/>')
            y += 8
        label_y = y + 22 if label_column else y + 12
        body.append(
            f'<text x="{pad}" y="{label_y}" font-size="13" font-weight="700" letter-spacing="1.2" '
            f'fill="{theme["accent"]}">{escape(name.upper())}</text>'
        )
        if not label_column:
            y += 24
        left = pad + label_column
        x = left
        for item in items:
            drawn, chip_width = chip(x, y, item, theme)
            if x + chip_width > width - pad:
                x, y = left, y + chip_height + gap
                drawn, chip_width = chip(x, y, item, theme)
            body.append(drawn)
            x += chip_width + gap
        y += chip_height + 18
    height = y + pad - 18
    card = (
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="14" '
        f'fill="{theme["card"]}" stroke="{theme["line"]}"/>'
    )
    alt = ". ".join(f"{name}: {', '.join(items)}" for name, items in STACK)
    return svg(width, height, alt, card + "\n" + "\n".join(body))


def data_uri(name):
    kind = "svg+xml" if name.endswith(".svg") else "webp"
    return f"data:image/{kind};base64," + base64.b64encode((OUT / name).read_bytes()).decode()


def card_group(cards, theme, width, size):
    """The cards of one row as SVG files, all as tall as the longest one."""
    pad, line = 16, round(size * 1.5)
    room = width - 2 * pad
    laid = [(card, wrap(card[3], size, room), wrap(card[4], size - 2, room)) for card in cards]
    top = pad + 40 + 34
    body_height = max(len(text) for _, text, _ in laid) * line
    tech_height = max(len(tech) for _, _, tech in laid) * (line - 2)
    height = top + body_height + 10 + tech_height + pad - 6
    for (slug, logo, title, text, tech_text), lines, tech in laid:
        parts = [
            f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="14" '
            f'fill="{theme["card"]}" stroke="{theme["line"]}"/>',
            f'<image x="{pad}" y="{pad}" width="40" height="40" href="{data_uri(logo)}"/>',
            f'<text x="{pad}" y="{pad + 66}" font-size="18" font-weight="700" fill="{theme["text"]}">{escape(title)}</text>',
            f'<text x="{width - pad}" y="{pad + 14}" font-size="16" text-anchor="end" fill="{theme["accent"]}">\u2197</text>',
        ]
        parts += [
            f'<text x="{pad}" y="{top + 12 + i * line}" font-size="{size}" fill="{theme["soft"]}">{escape(t)}</text>'
            for i, t in enumerate(lines)
        ]
        parts += [
            f'<text x="{pad}" y="{top + body_height + 22 + i * (line - 2)}" font-size="{size - 2}" '
            f'fill="{theme["accent"]}">{escape(t)}</text>'
            for i, t in enumerate(tech)
        ]
        yield slug, svg(width, height, f"{title}. {text} {tech_text}", "\n".join(parts))


for mode, theme in THEMES.items():
    (OUT / f"stack-{mode}.svg").write_text(panel(theme, 860, 190))
    (OUT / f"stack-narrow-{mode}.svg").write_text(panel(theme, 400, 0))
    for link in LINKS:
        drawn, width = chip(0, 0, link, theme, size=15, height=36, arrow=True)
        (OUT / f"link-{link.lower()}-{mode}.svg").write_text(svg(width + 1, 37, link, drawn))
    for group in CARDS:
        # Wide cards sit three in a row. Narrow ones are too wide to share a phone row.
        for suffix, width, size in (("", 214, 13), ("-narrow", 340, 15)):
            for slug, drawn in card_group(group, theme, width, size):
                (OUT / f"card-{slug}{suffix}-{mode}.svg").write_text(drawn)
