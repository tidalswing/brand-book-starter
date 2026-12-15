"""Check brand colors and render a dependency-free static sample."""
import argparse
import html
import json
import re
from pathlib import Path

TEXT = ("name", "tagline", "description")
PAIRS = (("ink", "canvas"), ("muted", "surface"), ("on_accent", "accent"))
COLORS = {name for pair in PAIRS for name in pair}


def load(path):
    with path.open(encoding="utf-8") as source:
        raw = source.read(16385)
    if len(raw) > 16384:
        raise ValueError("Brand file must be under 16 KiB of text.")
    data = json.loads(raw)
    if not isinstance(data, dict) or set(data) != {*TEXT, "colors"}:
        raise ValueError("Expected name, tagline, description, and colors only.")
    for key, limit in zip(TEXT, (60, 92, 240)):
        value = data[key]
        if not isinstance(value, str) or not 1 <= len(value.strip()) <= limit or any(
            ord(char) < 32 for char in value
        ):
            raise ValueError(f"{key} must be a single, nonempty line of at most {limit} characters.")
    colors = data.get("colors")
    if not isinstance(colors, dict) or set(colors) != COLORS:
        raise ValueError("Colors must match the six roles in example/brand.json.")
    if not all(isinstance(c, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", c) for c in colors.values()):
        raise ValueError("Use six-digit hex colors.")
    return data


def luminance(color):
    def linear(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    channels = [linear(int(color[i:i + 2], 16) / 255) for i in (1, 3, 5)]
    return sum(a * b for a, b in zip((0.2126, 0.7152, 0.0722), channels))


def contrast(a, b):
    low, high = sorted((luminance(a), luminance(b)))
    return (high + .05) / (low + .05)


def report(data):
    colors = data["colors"]
    ratios = [(foreground, background, contrast(colors[foreground], colors[background]))
              for foreground, background in PAIRS]
    for foreground, background, ratio in ratios:
        print(f"{foreground} on {background}: {ratio:.3f}:1 ({'pass' if ratio >= 4.5 else 'fail'})")
    return all(r >= 4.5 for _, _, r in ratios)


def preview(data):
    name, tagline, description = (html.escape(data[key]) for key in TEXT)
    css = ";".join(f"--{k.replace('_', '-')}:{v}" for k, v in data["colors"].items())
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>{name} · Brand sample</title>
<style>
:root{{{css};color-scheme:dark}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--canvas);color:var(--ink);font:1rem/1.6 system-ui,sans-serif}}
main{{max-width:74rem;margin:auto;padding:clamp(1.25rem,5vw,5rem)}}
header{{display:flex;align-items:center;gap:1rem;font-weight:700;overflow-wrap:anywhere}}
header svg{{width:3rem;height:3rem;flex:none}}
.hero{{padding:clamp(2.5rem,7vw,6rem) 0}}
h1{{font-size:clamp(2.3rem,8vw,5.6rem);letter-spacing:-.06em;line-height:1.06;margin:0 0 1.5rem;max-width:13ch;overflow-wrap:anywhere}}
.hero p{{max-width:36rem;font-size:1.15rem}}
.examples{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(17rem,100%),1fr));gap:1rem}}
article{{background:var(--surface);padding:1.4rem;border-radius:.65rem;color:var(--muted);overflow-wrap:anywhere}}
article h2{{font-size:1.2rem}}
.ref{{background:var(--accent);color:var(--on-accent);display:inline-block;padding:.2rem .65rem;border-radius:2rem;font-weight:650}}
footer{{margin-top:3rem}}
</style>
<main>
<header><svg role="img" aria-label="Abstract three-contour mark" viewBox="0 0 64 64"
fill="none" stroke="var(--ink)" stroke-width="3"><path d="M7 45 25 16 39 40 47 27 57 45M11 52H53M19 58H45"/></svg><span>{name}</span></header>
<section class="hero" aria-labelledby="headline"><p>01 / Introduction card</p><h1 id="headline">{tagline}</h1><p>{description}</p></section>
<section class="examples" aria-label="Applications">
<article><p>02 / Document masthead</p><h2>Field notes</h2><p>State what changed, what was checked, and what the next person needs to know.</p></article>
<article><p>03 / Project tile</p><h2>First pass</h2><p>One project, one useful outcome, and a clear handoff.</p><span class="ref">Example only</span></article>
</section>
<footer>Fictional brand sample · Built with Tidal Swing’s Brand Book Starter</footer>
</main>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for cmd in ("check", "preview"):
        sub = commands.add_parser(cmd)
        sub.add_argument("brand", type=Path)
        if cmd == "preview":
            sub.add_argument("-o", "--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        data = load(args.brand)
        if not report(data):
            raise ValueError("Adjust the colors before rendering.")
        if args.command == "preview":
            with args.output.open("x", encoding="utf-8") as f:
                f.write(preview(data))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Not completed: {exc}\n")


if __name__ == "__main__":
    main()
