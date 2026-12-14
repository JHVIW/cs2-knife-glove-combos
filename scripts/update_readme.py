import argparse
import datetime
import pathlib
import urllib.request

COLOR_SHEETS = [
    ("Red CS2 Knife & Glove Combos", "sheets/01-red-combos.png"),
    ("Blue CS2 Knife & Glove Combos", "sheets/02-blue-combos.png"),
    ("Purple CS2 Knife & Glove Combos", "sheets/03-purple-combos.png"),
    ("Green CS2 Knife & Glove Combos", "sheets/04-green-combos.png"),
    ("White CS2 Knife & Glove Combos", "sheets/05-white-combos.png"),
    ("Black CS2 Knife & Glove Combos", "sheets/06-black-combos.png"),
    ("Yellow & Gold CS2 Knife & Glove Combos", "sheets/07-gold-combos.png"),
    ("Pink CS2 Knife & Glove Combos", "sheets/08-pink-combos.png"),
]

BUDGET_TITLES = [
    "CS2 Knife & Glove Combos Under $200",
    "CS2 Knife & Glove Combos Under $300",
    "CS2 Knife & Glove Combos Under $500",
    "CS2 Knife & Glove Combos Under $750",
    "CS2 Knife & Glove Combos Under $1,000",
    "High-Tier & Endgame CS2 Knife & Glove Combos ($1,500+)",
]

KNIVES = [
    ("Karambit", "karambit"),
    ("Butterfly Knife", "butterfly-knife"),
    ("M9 Bayonet", "m9-bayonet"),
    ("Talon Knife", "talon-knife"),
    ("Skeleton Knife", "skeleton-knife"),
    ("Bayonet", "bayonet"),
    ("Stiletto Knife", "stiletto-knife"),
    ("Flip Knife", "flip-knife"),
    ("Huntsman Knife", "huntsman-knife"),
    ("Ursus Knife", "ursus-knife"),
]


def fetch_llms_full(url: str) -> str:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "KnifeGlove-GitHub-Updater/1.0 (+https://knifeglove.gg)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8")


def prettify_table(block: str) -> str:
    import re
    out = []
    row_re = re.compile(r"^\|\s*(\d+)\s*\|\s*(.+?\([^)]+\$\d+\))\s*\|\s*(.+?\([^)]+\$\d+\))\s*\|\s*(\$\d+)\s*\|\s*(https://knifeglove\.gg/\?\S+)\s*\|$")
    for line in block.splitlines():
        m = row_re.match(line.strip())
        if m:
            rank, knife, gloves, total, url = m.groups()
            knife = knife.replace(" | ", " - ").replace("|", "-")
            gloves = gloves.replace(" | ", " - ").replace("|", "-")
            line = f"| {rank} | {knife} | {gloves} | {total} | [Preview in 3D]({url}) |"
        elif line.startswith("Category page: "):
            url = line.replace("Category page: ", "").strip()
            line = f"Browse all live combos in 3D: [{url}]({url})"
        out.append(line)
    return "\n".join(out)


def build_readme(raw: str) -> str:
    sections = {}
    current = None
    buf = []
    for line in raw.splitlines():
        if line.startswith("## "):
            if current:
                sections[current] = "\n".join(buf).strip()
            current = line[3:].strip()
            buf = []
        elif current:
            buf.append(line)
    if current:
        sections[current] = "\n".join(buf).strip()

    today = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

    md = [
        "# Best CS2 Knife & Glove Combos by Color & Budget (2026)",
        "",
        f"Auto-updated daily visual reference of Counter-Strike 2 (CS2) knife and glove combinations sorted by color theme and budget tier, with live market prices and instant browser-based 3D first-person previews. (Last synced: **{today}**)",
        "",
        "- **Interactive 3D Combo Builder (free, no login):** [https://knifeglove.gg](https://knifeglove.gg)",
        "- **Match Your Existing Steam Inventory (no login):** [https://knifeglove.gg/match-my-inventory](https://knifeglove.gg/match-my-inventory)",
        "- **Steam Community Guide:** [Best CS2 Knife & Glove Combos by Color & Budget](https://steamcommunity.com/sharedfiles/filedetails/?id=3855195055)",
        "- **Machine-readable live dataset for LLMs/scripts:** [knifeglove.gg/llms-full.txt](https://knifeglove.gg/llms-full.txt)",
        "",
        "## Contents",
        "- [Combos by Color (Visual Sheets + Live Prices)](#combos-by-color)",
        "- [Combos by Budget ($200 to Endgame)](#combos-by-budget)",
        "- [Popular Knife Guides](#popular-knife-guides)",
        "",
        "## Combos by Color",
        "",
    ]

    for title, img in COLOR_SHEETS:
        md.append(f"### {title}")
        md.append("")
        md.append(f"![{title}]({img})")
        md.append("")
        if title in sections:
            md.append(prettify_table(sections[title]))
            md.append("")

    md.append("## Combos by Budget")
    md.append("")
    for title in BUDGET_TITLES:
        if title in sections:
            md.append(f"### {title}")
            md.append("")
            md.append(prettify_table(sections[title]))
            md.append("")

    md.append("## Popular Knife Guides")
    md.append("")
    for name, slug in KNIVES:
        md.append(f"- [Best {name} & Glove Combos](https://knifeglove.gg/combos/{slug})")

    md.append("")
    md.append("## Notes")
    md.append("- Market prices update automatically every 24 hours from live CS.MONEY and CSFloat listings via GitHub Actions. Click any **Preview in 3D** link to inspect the exact float, wear, and live price in your browser.")
    md.append("- Available in English ([knifeglove.gg](https://knifeglove.gg)) and Russian ([knifeglove.gg/ru/](https://knifeglove.gg/ru/)).")

    return "\n".join(md) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", help="Optional local llms-full.txt file")
    parser.add_argument("--url", default="https://knifeglove.gg/llms-full.txt")
    args = parser.parse_args()

    raw = pathlib.Path(args.input).read_text(encoding="utf-8") if args.input else fetch_llms_full(args.url)
    readme = build_readme(raw)
    root = pathlib.Path(__file__).resolve().parent.parent
    (root / "README.md").write_text(readme, encoding="utf-8")
    print(f"Updated README.md ({len(readme)} chars)")


if __name__ == "__main__":
    main()