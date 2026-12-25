
import json
import os
import urllib.request
import urllib.error
import xml.sax.saxutils as xml

USERNAME = "Deep-o525"
PORTFOLIO = "https://deep-o525.github.io/deep-01-portfolio-/"
LINKEDIN = "https://www.linkedin.com/in/deep-chauhan-660a0732a/"

OUT = "assets"
os.makedirs(OUT, exist_ok=True)

TOKEN = os.environ.get("GITHUB_TOKEN", "")

def api(path):
    url = "https://api.github.com" + path
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Deep-Profile-Generator"
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"

    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))

def safe(value):
    return xml.escape(str(value))

def save(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)

def card(title, subtitle, width=1000, height=180):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
<stop offset="0%" stop-color="#101d35"/>
<stop offset="100%" stop-color="#080d19"/>
</linearGradient>
<linearGradient id="line">
<stop stop-color="#38bdf8"/>
<stop offset="100%" stop-color="#8b5cf6"/>
</linearGradient>
</defs>
<rect width="100%" height="100%" rx="22" fill="url(#bg)"/>
<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="21" fill="none" stroke="#243b59"/>
<path d="M0 145 H{width} M820 0 V{height}" stroke="#18314b" opacity=".55"/>
<circle cx="900" cy="55" r="85" fill="#38bdf8" opacity=".045"/>
<circle cx="900" cy="55" r="58" fill="none" stroke="#38bdf8" opacity=".16"/>
<rect x="34" y="30" width="5" height="38" rx="2" fill="url(#line)"/>
<text x="58" y="58" fill="#f1f5f9" font-family="Arial,sans-serif" font-size="29" font-weight="700">{safe(title)}</text>
<text x="58" y="98" fill="#9fb2c9" font-family="Arial,sans-serif" font-size="17">{safe(subtitle)}</text>
<path d="M58 128 H220" stroke="url(#line)" stroke-width="3" stroke-linecap="round"/>
</svg>'''

def stat_card(user, repos, stars, followers):
    items = [
        ("PUBLIC REPOS", repos),
        ("TOTAL STARS", stars),
        ("FOLLOWERS", followers)
    ]
    blocks = ""
    for i, (label, value) in enumerate(items):
        x = 55 + i * 305
        blocks += f'''
        <text x="{x}" y="92" fill="#38bdf8" font-size="34" font-weight="700" font-family="Arial">{value}</text>
        <text x="{x}" y="125" fill="#9fb2c9" font-size="14" letter-spacing="1.5" font-family="Arial">{label}</text>'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="170" viewBox="0 0 1000 170">
<rect width="1000" height="170" rx="22" fill="#0b1424" stroke="#243b59"/>
<text x="55" y="42" fill="#f1f5f9" font-size="18" font-weight="700" font-family="Arial">{safe(user)} / GITHUB OVERVIEW</text>
{blocks}
</svg>'''

def language_card(languages):
    total = sum(languages.values()) or 1
    colors = {
        "C": "#5993d1", "C++": "#f08c5a",
        "JavaScript": "#e8d44d", "Python": "#4b9bd8",
        "HTML": "#e76f51", "CSS": "#8b72d9",
        "Java": "#dc7657", "TypeScript": "#3986c8"
    }
    x = 55
    bars = ""
    labels = ""
    for name, amount in sorted(languages.items(), key=lambda x: x[1], reverse=True)[:6]:
        pct = amount / total * 100
        w = max(5, 890 * pct / 100)
        color = colors.get(name, "#38bdf8")
        bars += f'<rect x="{x}" y="75" width="{w:.1f}" height="14" rx="5" fill="{color}"/>'
        labels += f'<text x="{x}" y="125" fill="#cbd5e1" font-size="15" font-family="Arial">{safe(name)} · {pct:.1f}%</text>'
        x += w
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="160" viewBox="0 0 1000 160">
<rect width="1000" height="160" rx="22" fill="#0b1424" stroke="#243b59"/>
<text x="55" y="40" fill="#f1f5f9" font-size="20" font-weight="700" font-family="Arial">LANGUAGE DISTRIBUTION</text>
{bars}
{labels}
</svg>'''

def project_card(title, description, link, number):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="180" viewBox="0 0 1000 180">
<rect width="1000" height="180" rx="22" fill="#0b1424" stroke="#243b59"/>
<text x="45" y="48" fill="#38bdf8" font-size="15" font-family="Arial" letter-spacing="2">{safe(number)}</text>
<text x="45" y="88" fill="#f1f5f9" font-size="27" font-weight="700" font-family="Arial">{safe(title)}</text>
<text x="45" y="120" fill="#9fb2c9" font-size="17" font-family="Arial">{safe(description)}</text>
<text x="45" y="153" fill="#38bdf8" font-size="14" font-family="Arial">{safe(link)}</text>
<circle cx="900" cy="90" r="45" fill="none" stroke="#38bdf8" opacity=".35" stroke-width="2"/>
<path d="M880 90 H920 M900 70 V110" stroke="#8b5cf6" stroke-width="3" stroke-linecap="round"/>
</svg>'''

def main():
    print("Fetching GitHub profile data...")

    try:
        user = api(f"/users/{USERNAME}")
        repos = api(f"/users/{USERNAME}/repos?per_page=100&sort=updated")
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as error:
        print("GitHub API unavailable:", error)
        print("No assets were updated.")
        return

    own_repos = [
        r for r in repos
        if not r.get("fork") and not r.get("archived")
    ]

    stars = sum(r.get("stargazers_count", 0) for r in own_repos)
    languages = {}

    for repo in own_repos[:30]:
        try:
            data = api(f"/repos/{USERNAME}/{repo['name']}/languages")
            for language, amount in data.items():
                languages[language] = languages.get(language, 0) + amount
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError):
            continue

    stats = {
        "username": USERNAME,
        "public_repos": user.get("public_repos", 0),
        "followers": user.get("followers", 0),
        "stars": stars,
        "languages": languages
    }

    with open("profile_stats.json", "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)

    save("hero.svg", card("DEEP CHAUHAN", "IT Student  /  Software Engineering  /  Building & Learning"))
    save("stack.svg", card("TECH STACK", "C  •  C++  •  Data Structures  •  JavaScript  •  React (Learning)"))
    save("stats.svg", stat_card(USERNAME, stats["public_repos"], stars, stats["followers"]))
    save("languages.svg", language_card(languages))

    save("project-algovision.svg", project_card(
        "AlgoVision", "Interactive DSA learning and visualization project",
        "github.com/Deep-o525/algovision", "01 / PROJECT"
    ))
    save("project-ss-road-carriers.svg", project_card(
        "SS Road Carriers", "Logistics website project",
        "github.com/Deep-o525/ss-road-carriers", "02 / PROJECT"
    ))
    save("project-portfolio.svg", project_card(
        "Personal Portfolio", "A personal developer portfolio",
        PORTFOLIO, "03 / PROJECT"
    ))

    save("connect-github.svg", card("GITHUB", "github.com/Deep-o525", 1000, 130))
    save("connect-linkedin.svg", card("LINKEDIN", "linkedin.com/in/deep-chauhan-660a0732a", 1000, 130))
    save("footer.svg", card("BUILD • LEARN • IMPROVE", "One step at a time.", 1000, 130))

    print("Profile assets generated successfully!")

if __name__ == "__main__":
    main()

