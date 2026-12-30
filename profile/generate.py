#!/usr/bin/env python3
"""Generate the Engineering Notebook cards from public GitHub data."""
import json, os, urllib.request, xml.sax.saxutils as sax
from collections import Counter

USER = "Deep-o525"
OUT = "assets"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
os.makedirs(OUT, exist_ok=True)
INK, PAPER, WHITE = "#17191D", "#F2F3F4", "#FFFFFF"
MUTED, LINE, RED, BLUE, TEAL = "#737982", "#D6D9DE", "#E34B4B", "#477BFF", "#47A99A"

def api(path):
    headers = {"Accept":"application/vnd.github+json","User-Agent":"Deep-Engineering-Notebook"}
    if TOKEN: headers["Authorization"] = "Bearer " + TOKEN
    req = urllib.request.Request("https://api.github.com"+path, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def esc(v): return sax.escape(str(v))
def start(w,h,bg=PAPER): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" rx="12" fill="{bg}"/>'
def save(name, content):
    with open(os.path.join(OUT,name),"w",encoding="utf-8") as f: f.write(content)

def hero():
    s=start(1200,330,INK)
    s+=f'''<defs><pattern id="g" width="30" height="30" patternUnits="userSpaceOnUse"><path d="M30 0H0V30" fill="none" stroke="#FFFFFF" stroke-opacity=".07"/></pattern></defs>
<rect width="1200" height="330" rx="12" fill="url(#g)"/>
<path d="M820 0V330M850 0V330" stroke="#FFFFFF" stroke-opacity=".10"/>
<path d="M900 45H1150M900 54H1080M900 63H1120" stroke="#FFFFFF" stroke-opacity=".25"/>
<text x="62" y="55" fill="{RED}" font-family="monospace" font-size="14" letter-spacing="3">DC / ENGINEERING NOTEBOOK</text>
<text x="62" y="154" fill="{WHITE}" font-family="Arial,sans-serif" font-size="76" font-weight="700">Deep Chauhan</text>
<text x="66" y="205" fill="#D7DBE1" font-family="monospace" font-size="23" letter-spacing="2">SOFTWARE ENGINEERING</text>
<path d="M66 235H540" stroke="{RED}" stroke-width="4"/>
<text x="66" y="274" fill="#AEB4BD" font-family="Arial,sans-serif" font-size="18">Understand the system. Build the thing. Improve the details.</text>
<text x="66" y="308" fill="#7F8792" font-family="monospace" font-size="12" letter-spacing="2">PROGRAMMING / PROBLEM SOLVING / PRACTICAL BUILDS</text>
<g transform="translate(930 120)" fill="none" stroke="{BLUE}" stroke-width="2">
<rect x="0" y="0" width="180" height="120" rx="5" stroke-opacity=".9"/>
<path d="M22 24H76V54H130M76 54V92H150M130 54V24H158" stroke="{BLUE}"/>
<circle cx="22" cy="24" r="5" fill="{RED}" stroke="none"/><circle cx="130" cy="54" r="5" fill="{RED}" stroke="none"/><circle cx="150" cy="92" r="5" fill="{RED}" stroke="none"/>
<path d="M90 -20V0M90 120V140M-20 60H0M180 60H200" stroke="#7F8792"/>
</g></svg>'''
    return s

def stats_card(user, stars):
    values=[("PUBLIC REPOSITORIES",user.get("public_repos",0)),("STARS ON OWN PUBLIC REPOS",stars),("FOLLOWERS",user.get("followers",0)),("FOLLOWING",user.get("following",0))]
    s=start(1200,190)
    s+=f'<text x="32" y="39" fill="{MUTED}" font-family="monospace" font-size="13" letter-spacing="2">GITHUB / PUBLIC ACCOUNT DATA</text>'
    for i,(label,value) in enumerate(values):
        x=32+i*292
        accent=[RED,BLUE,TEAL,INK][i]
        s+=f'<rect x="{x}" y="60" width="270" height="98" rx="7" fill="{WHITE}" stroke="{LINE}"/>'
        s+=f'<rect x="{x}" y="60" width="5" height="98" rx="2" fill="{accent}"/>'
        s+=f'<text x="{x+20}" y="111" fill="{INK}" font-family="Arial" font-size="39" font-weight="700">{value:,}</text>'
        s+=f'<text x="{x+20}" y="139" fill="{MUTED}" font-family="monospace" font-size="10">{esc(label)}</text>'
    return s+"</svg>"

def language_card(languages):
    ranked=sorted(languages.items(),key=lambda x:x[1],reverse=True)[:6]
    total=sum(v for _,v in ranked) or 1
    palette=["#477BFF","#E34B4B","#47A99A","#E0A23D","#7B6CE0","#6D7785"]
    s=start(1200,190,INK)
    s+='<text x="32" y="38" fill="#AEB4BD" font-family="monospace" font-size="13" letter-spacing="2">LANGUAGE BREAKDOWN / PUBLIC REPOSITORY CODE VOLUME</text>'
    x=32
    for i,(name,value) in enumerate(ranked):
        width=1136*value/total
        s+=f'<rect x="{x:.1f}" y="62" width="{max(width-3,1):.1f}" height="13" rx="2" fill="{palette[i]}"/>'
        x+=width
    x,y=32,112
    for i,(name,value) in enumerate(ranked):
        s+=f'<rect x="{x}" y="{y-10}" width="9" height="9" rx="2" fill="{palette[i]}"/>'
        s+=f'<text x="{x+16}" y="{y}" fill="#F2F3F4" font-family="Arial" font-size="14">{esc(name)}  {value/total*100:.1f}%</text>'
        x+=185
        if (i+1)%4==0: x,y=32,y+36
    if not ranked: s+='<text x="32" y="110" fill="#FFFFFF" font-family="Arial" font-size="18">No language data available.</text>'
    return s+"</svg>"

def project(name,number,summary,accent):
    return start(560,180)+f'''<rect x="18" y="18" width="6" height="144" rx="3" fill="{accent}"/>
<text x="44" y="48" fill="{MUTED}" font-family="monospace" font-size="12" letter-spacing="2">BUILD / {number}</text>
<text x="44" y="91" fill="{INK}" font-family="Arial" font-size="32" font-weight="700">{esc(name)}</text>
<path d="M44 110H510" stroke="{LINE}"/>
<text x="44" y="140" fill="{MUTED}" font-family="Arial" font-size="15">{esc(summary)}</text></svg>'''

def focus():
    rows=[("01","C / C++","Programming fundamentals",RED),("02","DSA","Problem solving and core data structures",BLUE),("03","JAVASCRIPT","Language fundamentals and the web",TEAL),("04","REACT","Building practical interfaces","#E0A23D")]
    s=start(1200,255)
    s+=f'<text x="32" y="38" fill="{MUTED}" font-family="monospace" font-size="13" letter-spacing="2">WORKBENCH / LEARNING IN PROGRESS</text>'
    for i,(num,name,detail,accent) in enumerate(rows):
        y=72+i*43
        s+=f'<path d="M32 {y+15}H1168" stroke="{LINE}"/>'
        s+=f'<text x="38" y="{y}" fill="{accent}" font-family="monospace" font-size="13">{num}</text>'
        s+=f'<text x="100" y="{y}" fill="{INK}" font-family="Arial" font-size="17" font-weight="700">{name}</text>'
        s+=f'<text x="360" y="{y}" fill="{MUTED}" font-family="Arial" font-size="16">{detail}</text>'
    return s+"</svg>"

def main():
    user=api(f"/users/{USER}")
    repos=api(f"/users/{USER}/repos?per_page=100&type=owner&sort=updated")
    own=[r for r in repos if not r.get("fork") and not r.get("archived")]
    stars=sum(r.get("stargazers_count",0) for r in own)
    languages=Counter()
    for repo in own:
        try: languages.update(api(f"/repos/{USER}/{repo['name']}/languages"))
        except Exception as error: print("Language data skipped for",repo["name"],error)
    snapshot={"username":USER,"public_repositories":user.get("public_repos",0),"followers":user.get("followers",0),"following":user.get("following",0),"stars_on_own_public_nonfork_repositories":stars,"language_bytes":dict(languages)}
    with open("profile_stats.json","w",encoding="utf-8") as f: json.dump(snapshot,f,indent=2)
    save("hero.svg",hero())
    save("stats.svg",stats_card(user,stars))
    save("languages.svg",language_card(languages))
    save("project-algovision.svg",project("AlgoVision","01","Visual learning for algorithms and data structures.",RED))
    save("project-carriers.svg",project("SS Road Carriers","02","A digital experience for a transport business.",BLUE))
    save("project-portfolio.svg",project("DEEP / Portfolio","03","A personal space for projects and experiments.",TEAL))
    save("focus.svg",focus())
    print("Engineering Notebook assets generated successfully.")

if __name__=="__main__": main()
