#!/usr/bin/env python3
"""Generate the DC Digital Universe profile cards from live GitHub REST data."""
import json
import os
import urllib.request
import urllib.error
import xml.sax.saxutils as xml
from collections import Counter
from datetime import datetime, timezone

USERNAME = "Deep-o525"
PORTFOLIO = "https://deep-o525.github.io/deep-01-portfolio-/"
OUT = "assets"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
os.makedirs(OUT, exist_ok=True)

PALETTE = {
    "ink": "#111111", "paper": "#F3F1E9", "lime": "#C7F36B",
    "purple": "#6039F5", "blue": "#319BF5", "orange": "#FF8247",
    "teal": "#2CCFB5", "muted": "#6D6B64", "line": "#D8D5CA"
}
LANG_COLORS = {
    "TypeScript": "#319BF5", "JavaScript": "#F4D83D", "Python": "#3572A5",
    "C": "#555555", "C++": "#F06B48", "HTML": "#FF8247",
    "CSS": "#6039F5", "Java": "#E76F51", "Shell": "#2CCFB5"
}

def api(path):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "DC-Digital-Universe",
        "X-GitHub-Api-Version": "2022-11-28"
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    request = urllib.request.Request("https://api.github.com" + path, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def esc(value):
    return xml.escape(str(value))

def save(name, svg):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as handle:
        handle.write(svg)

def svg_start(width, height, bg):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><rect width="{width}" height="{height}" rx="25" fill="{bg}"/>'

def hero():
    return f'''{svg_start(1200, 340, PALETTE["ink"])}
<defs><pattern id="grid" width="34" height="34" patternUnits="userSpaceOnUse"><path d="M34 0H0V34" fill="none" stroke="#FFFFFF" opacity=".075"/></pattern>
<linearGradient id="orb" x1="0" x2="1" y1="0" y2="1"><stop stop-color="{PALETTE["lime"]}"/><stop offset="1" stop-color="{PALETTE["teal"]}"/></linearGradient></defs>
<rect width="1200" height="340" rx="25" fill="url(#grid)"/>
<circle cx="1000" cy="142" r="124" fill="none" stroke="#FFFFFF" opacity=".13" stroke-width="1.5"/>
<circle cx="1000" cy="142" r="96" fill="none" stroke="#FFFFFF" opacity=".18" stroke-width="1.5"/>
<circle cx="1000" cy="142" r="69" fill="url(#orb)"/>
<rect x="840" y="212" width="86" height="86" rx="20" fill="{PALETTE["purple"]}" transform="rotate(-12 883 255)"/>
<circle cx="1133" cy="302" r="75" fill="{PALETTE["orange"]}"/>
<text x="54" y="46" fill="{PALETTE["lime"]}" font-size="13" font-family="monospace" letter-spacing="2">GITHUB.COM/DEEP-O525</text>
<rect x="850" y="26" width="292" height="30" rx="15" fill="{PALETTE["lime"]}"/>
<circle cx="870" cy="41" r="5" fill="{PALETTE["ink"]}"/>
<text x="885" y="46" fill="{PALETTE["ink"]}" font-size="12" font-family="monospace" letter-spacing="1">OPEN TO BUILDING &amp; LEARNING</text>
<text x="54" y="150" fill="#FFFFFF" font-size="88" font-weight="800" font-family="Arial,sans-serif">Deep</text>
<text x="54" y="235" fill="{PALETTE["lime"]}" font-size="88" font-weight="800" font-family="Arial,sans-serif">Chauhan</text>
<text x="58" y="274" fill="#FFFFFF" font-size="22" font-weight="700" font-family="Arial,sans-serif">Software Engineering / Problem Solving</text>
<text x="58" y="305" fill="#B7B7B7" font-size="14" font-family="Arial,sans-serif">Learning fundamentals. Building practical things. Improving every iteration.</text>
<text x="54" y="327" fill="{PALETTE["lime"]}" font-size="10" font-family="monospace" letter-spacing="2">DC / DIGITAL UNIVERSE — 01</text>
</svg>'''

def stat_card(repos, stars, followers, following):
    cards = [
        ("PUBLIC REPOSITORIES", repos, PALETTE["purple"], "#FFFFFF"),
        ("STARS EARNED", stars, PALETTE["lime"], PALETTE["ink"]),
        ("FOLLOWERS", followers, PALETTE["blue"], PALETTE["ink"]),
        ("FOLLOWING", following, PALETTE["orange"], PALETTE["ink"])
    ]
    markup = svg_start(1200, 235, PALETTE["paper"])
    markup += f'<text x="36" y="43" font-size="15" font-family="monospace" letter-spacing="2" fill="{PALETTE["muted"]}">GITHUB / ACCOUNT SNAPSHOT</text>'
    for i, (label, value, color, text_color) in enumerate(cards):
        x = 36 + i * 291
        markup += f'<rect x="{x}" y="67" width="270" height="132" rx="18" fill="{color}"/>'
        markup += f'<text x="{x+20}" y="135" font-size="51" font-weight="800" fill="{text_color}" font-family="Arial">{value:,}</text>'
        markup += f'<text x="{x+20}" y="170" font-size="12" letter-spacing="1" fill="{text_color}" font-family="monospace">{label}</text>'
    return markup + "</svg>"

def language_card(languages):
    total = sum(languages.values()) or 1
    ranked = sorted(languages.items(), key=lambda item: item[1], reverse=True)[:6]
    x, y, width = 38, 124, 1124
    markup = svg_start(1200, 300, PALETTE["blue"])
    markup += f'<text x="38" y="45" font-family="monospace" font-size="14" letter-spacing="2" fill="#07345A">LANGUAGES / WHAT MY PUBLIC CODE CONTAINS</text>'
    if ranked:
        top_name, top_amount = ranked[0]
        markup += f'<text x="38" y="112" font-family="Arial" font-size="68" font-weight="800" fill="{PALETTE["ink"]}">{esc(top_name)}</text>'
        markup += f'<text x="730" y="110" font-family="Arial" font-size="34" font-weight="800" fill="{PALETTE["ink"]}">{top_amount/total*100:.1f}%</text>'
        for name, amount in ranked:
            pct = amount / total * 100
            w = width * amount / sum(v for _, v in ranked)
            markup += f'<rect x="{x}" y="{y}" width="{w:.1f}" height="17" rx="8" fill="{LANG_COLORS.get(name, PALETTE["teal"])}"/>'
            x += w
        legend_x, legend_y = 38, 196
        for idx, (name, amount) in enumerate(ranked):
            if idx == 3:
                legend_x, legend_y = 38, 246
            pct = amount / total * 100
            markup += f'<circle cx="{legend_x+6}" cy="{legend_y-5}" r="6" fill="{LANG_COLORS.get(name, PALETTE["teal"])}"/>'
            markup += f'<text x="{legend_x+19}" y="{legend_y}" font-family="Arial" font-size="16" fill="{PALETTE["ink"]}">{esc(name)}  {pct:.1f}%</text>'
            legend_x += 280
    else:
        markup += f'<text x="38" y="135" font-family="Arial" font-size="28" fill="{PALETTE["ink"]}">No language data available yet</text>'
    return markup + "</svg>"

def project_card(title, subtitle, description, number, color):
    return f'''{svg_start(560, 245, PALETTE["paper"])}
<rect x="16" y="16" width="528" height="106" rx="17" fill="{color}"/>
<circle cx="493" cy="42" r="17" fill="{PALETTE["ink"]}"/>
<path d="M485 42h16m-7 -7 7 7-7 7" stroke="#FFFFFF" stroke-width="2" fill="none"/>
<text x="35" y="47" font-family="monospace" font-size="12" fill="{PALETTE["ink"]}">{esc(number)} / FEATURED BUILD</text>
<text x="35" y="96" font-family="Arial" font-size="48" font-weight="800" fill="{PALETTE["ink"]}">{esc(title)}</text>
<text x="28" y="160" font-family="Arial" font-size="20" font-weight="700" fill="{PALETTE["ink"]}">{esc(subtitle)}</text>
<text x="28" y="194" font-family="Arial" font-size="15" fill="{PALETTE["muted"]}">{esc(description)}</text>
<text x="28" y="222" font-family="monospace" font-size="11" fill="{PALETTE["muted"]}">OPEN REPOSITORY ↗</text>
</svg>'''

def focus_card():
    rows = [
        ("01", "C / C++", "Strengthening programming fundamentals", PALETTE["purple"]),
        ("02", "DSA", "Practising problem solving", PALETTE["lime"]),
        ("03", "JAVASCRIPT", "Exploring the language and its ecosystem", PALETTE["blue"]),
        ("04", "REACT", "Currently learning through projects", PALETTE["orange"])
    ]
    out = svg_start(1200, 280, PALETTE["paper"])
    out += f'<text x="34" y="43" font-family="monospace" font-size="14" letter-spacing="2" fill="{PALETTE["muted"]}">NOW / CURRENT LEARNING TRACKS</text>'
    for i, (num, title, desc, color) in enumerate(rows):
        y = 76 + i * 49
        out += f'<rect x="34" y="{y-23}" width="1132" height="39" rx="10" fill="#FFFFFF"/>'
        out += f'<rect x="34" y="{y-23}" width="8" height="39" rx="4" fill="{color}"/>'
        out += f'<text x="62" y="{y+2}" font-family="monospace" font-size="12" fill="{PALETTE["muted"]}">{num}</text>'
        out += f'<text x="115" y="{y+2}" font-family="Arial" font-size="17" font-weight="700" fill="{PALETTE["ink"]}">{title}</text>'
        out += f'<text x="360" y="{y+2}" font-family="Arial" font-size="15" fill="{PALETTE["muted"]}">{desc}</text>'
    return out + "</svg>"

def simple_card(title, subtitle, color):
    return f'''{svg_start(560, 155, color)}
<text x="28" y="45" font-family="monospace" font-size="13" letter-spacing="2" fill="{PALETTE["ink"]}">{esc(title)}</text>
<text x="28" y="91" font-family="Arial" font-size="23" font-weight="700" fill="{PALETTE["ink"]}">{esc(subtitle)}</text>
<text x="28" y="126" font-family="monospace" font-size="11" fill="{PALETTE["ink"]}">DEEP-O525 / DIGITAL UNIVERSE</text>
</svg>'''

def main():
    print("Fetching public GitHub account and repository data...")
    user = api(f"/users/{USERNAME}")
    repositories = api(f"/users/{USERNAME}/repos?per_page=100&sort=updated&type=owner")
    own = [r for r in repositories if not r.get("fork") and not r.get("archived")]
    stars = sum(r.get("stargazers_count", 0) for r in own)
    languages = Counter()
    for repo in own:
        try:
            data = api(f"/repos/{USERNAME}/{repo['name']}/languages")
            languages.update(data)
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError):
            print("Skipping language data for", repo["name"])
    stats = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "username": USERNAME,
        "public_repositories": user.get("public_repos", 0),
        "followers": user.get("followers", 0),
        "following": user.get("following", 0),
        "stars_on_public_nonfork_repositories": stars,
        "languages": dict(languages)
    }
    with open("profile_stats.json", "w", encoding="utf-8") as handle:
        json.dump(stats, handle, indent=2)
    save("hero.svg", hero())
    save("stats.svg", stat_card(stats["public_repositories"], stars, stats["followers"], stats["following"]))
    save("languages.svg", language_card(languages))
    save("project-algovision.svg", project_card("AlgoVision", "Interactive DSA learning", "Visualising algorithms, step by step.", "01", PALETTE["lime"]))
    save("project-ss-road-carriers.svg", project_card("SS Road Carriers", "Logistics web project", "A digital experience for a transport business.", "02", PALETTE["orange"]))
    save("project-portfolio.svg", project_card("DEEP / Portfolio", "Personal developer space", "Projects, experiments and the build journey.", "03", PALETTE["purple"]))
    save("focus.svg", focus_card())
    save("connect-github.svg", simple_card("GITHUB", "github.com/Deep-o525", PALETTE["lime"]))
    save("connect-linkedin.svg", simple_card("LINKEDIN", "Professional connection", PALETTE["blue"]))
    save("footer.svg", simple_card("BUILD. LEARN. EVOLVE.", "Made with intention by Deep.", PALETTE["ink"]).replace(PALETTE["ink"], "#C7F36B"))
    print("Generated dashboard assets and profile_stats.json.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("Profile generation failed; refusing to publish partial stats:", exc)
        raise
