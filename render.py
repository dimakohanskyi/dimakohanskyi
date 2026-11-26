#!/usr/bin/env python3
"""Renders assets/*-{dark,light}.svg. Edit the data below, run `python3 render.py`."""
# ponytail: static data, no GitHub API; add a scheduled Action + token if you want live stats.
from html import escape
from pathlib import Path

THEMES = {
    "dark": dict(bg="#0d1117", panel="#161b22", line="#30363d", fg="#e6edf3", m="#8b949e",
                 k="#ffa657", v="#a5d6ff", a="#2dd4bf", ok="#3fb950"),
    "light": dict(bg="#ffffff", panel="#f6f8fa", line="#d0d7de", fg="#1f2328", m="#656d76",
                  k="#bc4c00", v="#0550ae", a="#0f766e", ok="#1a7f37"),
}
FONT = 'Consolas, "JetBrains Mono", Menlo, monospace'

BANNER = [
    "██████╗ ██╗███╗   ███╗ █████╗ ",
    "██╔══██╗██║████╗ ████║██╔══██╗",
    "██║  ██║██║██╔████╔██║███████║",
    "██║  ██║██║██║╚██╔╝██║██╔══██║",
    "██████╔╝██║██║ ╚═╝ ██║██║  ██║",
    "╚═════╝ ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝",
]
# Numbers from analyze.py on 2026-11-26: 1,494 commits over 153 repos (personal + orgs, private included),
# languages weighted by your commits per repo, tools ranked by commits in repos that use them.
# (key, items ranked by your commits, % of your commits in repos using that area or None)
FETCH = [
    ("role", ["Backend", "Full-Stack"], None),
    ("backend", ["gRPC", "GraphQL", "FastAPI", "Django"], 66),
    ("data", ["Redis", "ClickHouse", "Postgres"], 62),
    ("async", ["Celery", "RabbitMQ", "Kafka"], 17),
    ("chain", ["EVM", "web3", "Solana"], 54),
    ("infra", ["Docker", "GH Actions", "Prometheus"], 81),
    ("front", ["React", "Tailwind", "Wails"], 13),
    ("commits", ["1,494", "153 repos", "3 orgs"], None),
]
LANGS = [("Python", 31.5, "#3572A5"), ("Go", 25.2, "#00ADD8"), ("TS/JS", 17.9, "#f1e05a"),
         ("HTML/CSS", 14.8, "#e34c26"), ("Shell", 7.6, "#89e051"), ("other", 3.0, "#8b949e")]
LOG = [  # (type, message, repo)
    ("feat", "notes screen: many notes, list to switch", "herdr-app"),
    ("feat", "notes screen with live markdown preview", "herdr-app"),
    ("feat", "pulse: repo scope, open PRs, activity", "herdr-app"),
    ("fix", "jira ticket opens in a side panel", "herdr-app"),
    ("feat", "local-first budgets, goals, net worth", "financist"),
]
CARDS = {
    "hyperflow": dict(
        url="hyperflow.finance", status="current",
        desc=["Backend engineer on a blockchain product:", "services, data pipelines and APIs."],
        stats=[("735", "commits"), ("21", "repos"), ("Go · Python", "main languages")],
        foot="ClickHouse · Postgres · gRPC · Docker · Prometheus"),
    "prodigy": dict(
        url="fx-prodigy", status="past", past=True,
        desc=["Backend and full-stack work on a trading", "platform."],
        stats=[("173", "commits"), ("9", "repos"), ("Python · Go", "main languages")],
        foot="FastAPI · gin · React · Postgres · Docker"),
    "financist": dict(
        url="github.com/dimakohanskyi/financist", status="shipping",
        desc=["Private, local-first finance tracker for macOS.", "Your data never leaves your machine."],
        flow=["Wails UI", "Go core", "SQLite file"], hot=1,
        foot="budgets · goals · multi-currency · CSV import"),
    "herdr-mods": dict(
        url="herdr-app · mods", status="contributing",
        desc=["Mods for the Herdr desktop app: Slack, Jira,", "notes, files and OpenSpec screens."],
        flow=["herdr-app", "mod JS", "Slack · Jira · gh"], hot=1,
        foot="GPUI · Rust · JavaScript mods"),
}


def svg(w, h, body, t, size=12):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family=\'{FONT}\' font-size="{size}px" fill="{t["fg"]}">'
            f'<style>text,tspan{{white-space:pre}}</style>{body}</svg>\n')


def fade(i, step=0.08):
    # starts at 0 from t=0 and stays visible where SMIL is unsupported (no opacity="0" attribute)
    d = i * step
    return (f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{d/(d+0.4):.3f};1" '
            f'dur="{d+0.4:.2f}s" fill="freeze"/>')


def tmux(t):
    W, H, split, hsplit = 900, 500, 330, 312
    o = [f'<rect width="{W}" height="{H}" rx="8" fill="{t["bg"]}"/>',
         f'<rect width="{W}" height="32" rx="8" fill="{t["panel"]}"/><rect y="24" width="{W}" height="8" fill="{t["panel"]}"/>',
         '<circle cx="16" cy="16" r="5" fill="#ff5f57"/><circle cx="32" cy="16" r="5" fill="#febc2e"/><circle cx="48" cy="16" r="5" fill="#28c840"/>',
         f'<text x="{W/2}" y="20" fill="{t["m"]}" text-anchor="middle">dima@dimakohanskyi: ~ — tmux</text>',
         f'<g stroke="{t["line"]}"><line x1="0" y1="32" x2="{W}" y2="32"/><line x1="{split}" y1="32" x2="{split}" y2="{H-26}"/>'
         f'<line x1="{split}" y1="{hsplit}" x2="{W}" y2="{hsplit}"/><line x1="0" y1="{H-26}" x2="{W}" y2="{H-26}"/></g>']

    def pane(x, y, n, name, extra=""):
        o.append(f'<text x="{x}" y="{y}"><tspan fill="{t["m"]}">┌ </tspan><tspan fill="{t["a"]}">{n}:{name}</tspan>'
                 f'<tspan fill="{t["m"]}">{escape(extra)}</tspan></text>')

    # left: banner
    pane(14, 52, 0, "banner", " ─ figlet dima")
    o.append(f'<g fill="{t["a"]}" font-size="15px">')
    for i, row in enumerate(BANNER):
        o.append(f'<text x="14" y="{110+i*17}" textLength="300" lengthAdjust="spacingAndGlyphs">{row}{fade(i)}</text>')
    o.append('</g>')
    for i, (cls, s) in enumerate([("m", "Dmytro Kokhanskyi"), ("a", "↓"), ("v", "backend that ships"), ("m", "local-first apps · automation")]):
        o.append(f'<text x="28" y="{250+i*20}" fill="{t[cls]}">{escape(s)}</text>')
    o.append(f'<text x="14" y="{H-44}"><tspan fill="{t["m"]}">└ </tspan><tspan fill="{t["k"]}">now</tspan>'
             f'<tspan fill="{t["m"]}"> ..... </tspan><tspan fill="{t["v"]}">Hyper Flow · financist</tspan></text>')

    # right top: neofetch
    x = split + 14
    pane(x, 52, 1, "neofetch")
    o.append(f'<text x="{x}" y="76"><tspan fill="{t["a"]}" font-weight="bold">dima@dimakohanskyi</tspan></text>')
    for i, (k, items, pct) in enumerate(FETCH):
        y, dots = 98 + i * 18, "." * (9 - len(k))
        first = t["a"] if pct else t["v"]  # most-used item stands out on rows that have a bar
        vals = f'<tspan fill="{first}" font-weight="{"bold" if pct else "normal"}">{escape(items[0])}</tspan>' + "".join(
            f'<tspan fill="{t["m"]}"> · </tspan><tspan fill="{t["v"]}">{escape(v)}</tspan>' for v in items[1:])
        o.append(f'<g>{fade(i+6)}<text x="{x}" y="{y}"><tspan fill="{t["k"]}">{k}</tspan>'
                 f'<tspan fill="{t["m"]}"> {dots} </tspan>{vals}</text>')
        if pct:  # 10-cell usage bar + percentage, right-aligned
            for c in range(10):
                on = c < round(pct / 10)
                o.append(f'<rect x="{W-140+c*9}" y="{y-9}" width="7" height="10" rx="1.5" '
                         f'fill="{t["a"] if on else t["line"]}"/>')
            o.append(f'<text x="{W-14}" y="{y}" text-anchor="end" fill="{t["m"]}">{pct}%</text>')
        o.append('</g>')
    # language bar: share of your commits, then a two-row legend
    bx, bw, by = x, W - x - 14, hsplit - 58
    for name, pct, col in LANGS:
        w = bw * pct / 100
        o.append(f'<rect x="{bx:.1f}" y="{by}" width="{max(w-2, 1):.1f}" height="8" rx="2" fill="{col}"/>')
        bx += w
    for i, (name, pct, col) in enumerate(LANGS):
        lx, ly = x + (i % 3) * 180, by + 26 + (i // 3) * 18
        o.append(f'<circle cx="{lx+4}" cy="{ly-4}" r="4" fill="{col}"/><text x="{lx+14}" y="{ly}">{escape(name)}'
                 f'<tspan fill="{t["m"]}"> {pct:.1f}%</tspan></text>')

    # right bottom: git log
    pane(x, hsplit + 20, 2, "git", " ─ log --oneline")
    for i, (typ, msg, repo) in enumerate(LOG):
        col = t["ok"] if typ == "feat" else t["k"]
        o.append(f'<text x="{x}" y="{hsplit+44+i*20}"><tspan fill="{col}">{typ:<5}</tspan>'
                 f'<tspan>{escape(msg)}</tspan><tspan fill="{t["m"]}">  ({repo})</tspan>{fade(i+14)}</text>')
    cur = f'<tspan fill="{t["a"]}">█<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></tspan>'
    o.append(f'<text x="{x}" y="{hsplit+44+len(LOG)*20}"><tspan fill="{t["ok"]}">❯ </tspan>{cur}</text>')

    # status bar
    o.append(f'<rect y="{H-26}" width="{W}" height="26" fill="{t["panel"]}"/>')
    o.append(f'<text x="14" y="{H-9}"><tspan fill="{t["a"]}">[dima]</tspan><tspan fill="{t["m"]}">  0:banner  1:neofetch  2:git*</tspan></text>')
    o.append(f'<text x="{W-14}" y="{H-9}" fill="{t["m"]}" text-anchor="end">backend @ Hyper Flow</text>')
    return svg(W, H, "".join(o), t)


def card(name, c, t):
    W, H = 440, 190
    o = [f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="10" fill="{t["panel"]}" stroke="{t["line"]}"/>',
         f'<text x="18" y="40" font-size="18px" font-weight="bold">{name}</text>',
         f'<text x="{18+len(name)*11+12}" y="40" font-size="10.5px" fill="{t["m"]}">{escape(c["url"])}</text>',
         f'<text x="{W-18}" y="38" font-size="10.5px" text-anchor="end" fill="{t["m"] if c.get("past") else t["ok"]}">'
         f'{"○" if c.get("past") else "●"} {c["status"]}'
         + ('' if c.get("past") else '<animate attributeName="opacity" values="1;.35;1" dur="2s" repeatCount="indefinite"/>')
         + '</text>']
    for i, line in enumerate(c["desc"]):
        o.append(f'<text x="18" y="{68+i*18}">{escape(line)}</text>')
    # org cards: stat tiles only, no architecture (it's private work)
    x = 18.0
    for val, label in c.get("stats", []):
        w = max(len(val) * 7.6, len(label) * 5.8) + 20
        o.append(f'<rect x="{x:.1f}" y="98" width="{w:.1f}" height="36" rx="5" fill="{t["bg"]}" stroke="{t["line"]}"/>')
        o.append(f'<text x="{x+10:.1f}" y="114" font-size="13px" font-weight="bold" fill="{t["a"]}">{escape(val)}</text>')
        o.append(f'<text x="{x+10:.1f}" y="128" font-size="9.5px" fill="{t["m"]}">{escape(label)}</text>')
        x += w + 10
    for i, step in enumerate(c.get("flow", [])):
        w = len(step) * 6.4 + 14
        hot = i == c["hot"]
        anim = '<animate attributeName="stroke-opacity" values="1;.35;1" dur="2.4s" repeatCount="indefinite"/>' if hot else ""
        o.append(f'<rect x="{x:.1f}" y="104" width="{w:.1f}" height="24" rx="5" fill="{t["bg"]}" stroke="{t["a"] if hot else t["line"]}">{anim}</rect>')
        o.append(f'<text x="{x+7:.1f}" y="120" font-size="10.5px" fill="{t["a"] if hot else t["fg"]}">{escape(step)}</text>')
        x += w
        if i < len(c["flow"]) - 1:
            o.append(f'<text x="{x+11:.1f}" y="120" font-size="10.5px" text-anchor="middle" fill="{t["m"]}">→</text>')
            x += 22
    o.append(f'<line x1="18" y1="146" x2="{W-18}" y2="146" stroke="{t["line"]}"/>')
    o.append(f'<text x="18" y="170" fill="{t["m"]}">{escape(c["foot"])}</text>')
    return svg(W, H, "".join(o), t, 11.5)


if __name__ == "__main__":
    out = Path(__file__).parent / "assets"
    out.mkdir(exist_ok=True)
    for mode, t in THEMES.items():
        (out / f"tmux-{mode}.svg").write_text(tmux(t))
        for name, c in CARDS.items():
            (out / f"card-{name}-{mode}.svg").write_text(card(name, c, t))
