"""Golden Hour profile cards -> assets/generated/*.svg  (data: GitHub GraphQL, no 3rd-party servers)
Usage: GH_TOKEN=... GH_USER=name python gen_cards.py [--demo]"""
import base64, datetime as dt, json, math, os, sys, textwrap, urllib.request
from xml.sax.saxutils import escape as esc

PLAYER_LEVEL = "20"          # <- badge "LV.xx" di kartu karakter (ubah sesukamu)
TAGLINE = "builder / fast learner"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "generated")
INK, CREAM, ORANGE, AMBER, RED, SAND, GREEN = "#2B1B17", "#FAF3E8", "#E07A3F", "#E09F5A", "#B5473A", "#EADFCB", "#8AA67A"
PAL = ["#B5473A", "#3D6B9A", "#8AA67A", "#D4A03C", "#7D6A97", "#3F8F8B"]
HEAT = [SAND, "#F2C98F", AMBER, ORANGE, RED]
W = 800
STYLE = """<style>
text{font-family:'DM Mono',ui-monospace,Menlo,Consolas,monospace}.serif{font-family:Fraunces,Georgia,'Times New Roman',serif}
.bar{transform-box:fill-box;transform-origin:0 50%;animation:grow 1.6s ease-out both}
.pulse{animation:pulse 1.8s ease-in-out infinite}.cur{animation:blink 1s steps(1) infinite}
.cell{animation:pop .5s ease-out both}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes pulse{0%,100%{opacity:.35}50%{opacity:1}}@keyframes blink{50%{opacity:0}}
@keyframes pop{from{opacity:0}to{opacity:1}}</style>"""

Q = """query($login:String!){user(login:$login){login name bio avatarUrl
followers{totalCount}
pinnedItems(first:6,types:REPOSITORY){nodes{... on Repository{name description stargazerCount pushedAt primaryLanguage{name}}}}
repositories(ownerAffiliations:OWNER,isFork:false,first:100,privacy:PUBLIC,orderBy:{field:PUSHED_AT,direction:DESC}){totalCount
nodes{name description stargazerCount pushedAt primaryLanguage{name}languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
repositoriesContributedTo(first:1,contributionTypes:[COMMIT,PULL_REQUEST,ISSUE,PULL_REQUEST_REVIEW]){totalCount}
pullRequests(first:1){totalCount} issues(first:1){totalCount}
contributionsCollection{totalCommitContributions totalPullRequestReviewContributions
contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}}}"""

def fetch(user, token):
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": Q, "variables": {"login": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-cards"})
    d = json.load(urllib.request.urlopen(req, timeout=30))
    if "errors" in d: raise SystemExit(d["errors"])
    u = d["data"]["user"]; c = u["contributionsCollection"]; repos = u["repositories"]["nodes"]
    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    pinned = [n for n in u["pinnedItems"]["nodes"] if n] or repos[:6]
    days = [x for w in c["contributionCalendar"]["weeks"] for x in w["contributionDays"]]
    avatar = None
    base = u["avatarUrl"] + ("&" if "?" in u["avatarUrl"] else "?") + "s=300"
    for url in (base, f"https://github.com/{user}.png?size=300", f"https://avatars.githubusercontent.com/{user}?s=300"):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "profile-cards"}), timeout=30)
            ctype = r.headers.get_content_type()
            if not ctype.startswith("image/"): raise ValueError("not an image: " + ctype)
            avatar = f"data:{ctype};base64," + base64.b64encode(r.read()).decode()
            print("avatar ok:", url); break
        except Exception as e:
            print("avatar failed:", url, e)
    return dict(login=u["login"], name=u["name"] or u["login"], bio=u["bio"] or "", avatar=avatar,
        followers=u["followers"]["totalCount"], repos=u["repositories"]["totalCount"],
        stars=sum(r["stargazerCount"] for r in repos), contrib_to=u["repositoriesContributedTo"]["totalCount"],
        prs=u["pullRequests"]["totalCount"], issues=u["issues"]["totalCount"], commits=c["totalCommitContributions"],
        reviews=c["totalPullRequestReviewContributions"], year=c["contributionCalendar"]["totalContributions"],
        langs=langs, pinned=pinned, days=days)

def demo():
    today = dt.date.today(); days = []; vals = {0: 2, 1: 3, 2: 1, 3: 2}
    for i in range(182, -1, -1):
        d = today - dt.timedelta(days=i); k = i
        n = vals.get(k, 1 if (k * 7) % 23 == 0 else 0)
        days.append(dict(contributionCount=n, date=d.isoformat()))
    return dict(login="Adhisty44", name="Adhistya Wildan", bio="a junior developer · interesting make · artificial intelligence. Working on ML and computer vision.",
        avatar=None, followers=0, repos=6, stars=0, contrib_to=0, prs=0, issues=0, commits=32, reviews=0, year=32,
        langs={"Jupyter Notebook": 96, "Python": 2, "HTML": 1},
        pinned=[dict(name=n, description=ds, stargazerCount=0, pushedAt=(dt.datetime.utcnow()-dt.timedelta(days=a)).isoformat()+"Z", primaryLanguage=dict(name=l))
                for n, ds, a, l in [
            ("Complexity-and-Running-Time-Analysis-of-Rabin-Karp-Algorithms-for-Hate-Speech-Detection", "Complexity and running-time analysis of Rabin-Karp for hate speech detection", 3, "Python"),
            ("Jet-Engine-Fault-Classification-on-NASA-C-MAPSS-Using-Support-Vector-Machine-ipynb", "Predictive maintenance: jet engine fault classification with SVM", 9, "Jupyter Notebook"),
            ("monitoring-and-prediction-system-fault-for-NASA-CMAPSS-Jet-Engine", "Monitoring and fault prediction system for NASA C-MAPSS", 12, "Jupyter Notebook"),
            ("crypto_tele_scraper", "Telegram crypto channel scraper", 30, "Python"),
            ("segmentasi-citra-menggunakan-kmeans-projek-ipnyb", "Image segmentation using K-Means", 45, "Jupyter Notebook"),
            ("Segmentasi-Citra-Menggunakan-K-Means-dengan-Sequential-OpenMP-dan-OpenCL", "K-Means image segmentation: sequential vs OpenMP vs OpenCL", 60, "Jupyter Notebook")]],
        days=days)

def trunc(s, n): s = (s or "").replace("\n", " ").strip(); return s if len(s) <= n else s[:n-1].rstrip() + "…"
def ago(iso):
    try: t = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except Exception: return ""
    s = (dt.datetime.now(dt.timezone.utc) - t).total_seconds(); d = int(s // 86400)
    return "today" if d < 1 else f"{d}d ago" if d < 30 else f"{d//30}mo ago" if d < 365 else f"{d//365}y ago"

def card(h, title, body, tag=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="{esc(title)}">{STYLE}'
        f'<rect x="7" y="9" width="{W-10}" height="{h-13}" rx="8" fill="{INK}"/>'
        f'<rect x="3" y="4" width="{W-10}" height="{h-13}" rx="8" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>'
        f'<rect x="3" y="4" width="{W-10}" height="22" rx="8" fill="{ORANGE}" stroke="{INK}" stroke-width="3"/>'
        f'<circle cx="20" cy="15" r="3.5" fill="{CREAM}"/><circle cx="33" cy="15" r="3.5" fill="#F2C98F"/><circle cx="46" cy="15" r="3.5" fill="{INK}"/>'
        f'<text x="{W//2}" y="19" text-anchor="middle" font-size="10" font-weight="bold" fill="{CREAM}" letter-spacing="2">{esc(title)}</text>'
        f'<text x="{W-22}" y="19" text-anchor="end" font-size="9" fill="{CREAM}" opacity=".9">{esc(tag)}</text>{body}</svg>')

def xp_of(s): return s["commits"] + 5*s["prs"] + 3*s["issues"] + 2*s["reviews"] + 5*s["stars"] + 3*s["followers"]

def now_showing(s):
    xp = xp_of(s); lv = 1 + int(math.sqrt(xp)); lo, hi = (lv-1)**2, lv**2; pct = (xp-lo)/(hi-lo)
    bio = textwrap.wrap(s["bio"] or "Hello! I build things with code.", 54)[:3]
    if len(textwrap.wrap(s["bio"] or "", 54)) > 3: bio[-1] = trunc(bio[-1], 52) + "…"
    b = f'<text x="24" y="56" font-size="10" font-weight="bold" fill="{ORANGE}" letter-spacing="3">NOW SHOWING</text>'
    b += f'<text class="serif" x="24" y="88" font-size="28" font-weight="bold" fill="{INK}">{esc(s["name"])}</text>'
    b += f'<text x="24" y="108" font-size="11" fill="{INK}" opacity=".7">@{esc(s["login"])} · {esc(TAGLINE)}</text>'
    b += f'<rect x="318" y="68" width="66" height="22" rx="4" fill="{ORANGE}" stroke="{INK}" stroke-width="2"/><text x="351" y="83" text-anchor="middle" font-size="11" font-weight="bold" fill="{CREAM}">LV.{esc(PLAYER_LEVEL)}</text>'
    for i, l in enumerate(bio): b += f'<text x="24" y="{134+i*16}" font-size="11.5" fill="{INK}">{esc(l)}</text>'
    for i, (k, v) in enumerate([("party", s["followers"]), ("quests", s["repos"]), ("loot", s["stars"]), ("contrib. to", s["contrib_to"])]):
        x = 24 + i*136
        b += f'<rect x="{x}" y="186" width="124" height="36" rx="5" fill="{SAND}" stroke="{INK}" stroke-width="2"/>'
        b += f'<text x="{x+12}" y="209" font-size="16" font-weight="bold" fill="{INK}">{v}</text><text x="{x+112}" y="209" text-anchor="end" font-size="9.5" fill="{INK}" opacity=".7">{k}</text>'
    b += f'<text x="24" y="246" font-size="10" font-weight="bold" fill="{INK}">XP {xp}</text><text x="560" y="246" text-anchor="end" font-size="10" fill="{INK}" opacity=".8">GH LV.{lv} → {lv+1}</text>'
    b += f'<rect x="84" y="238" width="400" height="10" rx="3" fill="{SAND}" stroke="{INK}" stroke-width="1.5"/><rect class="bar" x="85" y="239" width="{max(3,int(398*pct))}" height="8" rx="2" fill="{ORANGE}"/>'
    # avatar
    b += f'<rect x="590" y="50" width="176" height="176" rx="10" fill="{INK}"/><rect x="585" y="45" width="176" height="176" rx="10" fill="{SAND}" stroke="{INK}" stroke-width="3"/>'
    if s["avatar"]:
        b += f'<clipPath id="av"><rect x="591" y="51" width="164" height="164" rx="6"/></clipPath><image href="{s["avatar"]}" x="591" y="51" width="164" height="164" preserveAspectRatio="xMidYMid slice" clip-path="url(#av)"/>'
    else:
        b += f'<text class="serif" x="673" y="148" text-anchor="middle" font-size="56" font-weight="bold" fill="{ORANGE}">{esc("".join(w[0] for w in s["name"].split()[:2]).upper())}</text>'
    b += f'<g class="pulse"><circle cx="612" cy="246" r="4.5" fill="{GREEN}"/></g><text x="624" y="250" font-size="10.5" font-weight="bold" fill="{INK}">ON AIR · open to work</text>'
    return card(268, "NOW_SHOWING.exe", b, f"synced {dt.date.today().isoformat()}")

def quest_board(s):
    rows = s["pinned"][:6]; h = 52 + len(rows)*32 + 20
    b = ''.join(f'<text x="{x}" y="44" font-size="9" font-weight="bold" fill="{INK}" opacity=".55" letter-spacing="1.5" {a}>{t}</text>' for x, t, a in
                [(24, "CH", ""), (72, "QUEST", ""), (330, "BRIEFING", ""), (590, "CLASS", ""), (776, "UPDATED", 'text-anchor="end"')])
    for i, r in enumerate(rows):
        y = 52 + i*32; lang = (r.get("primaryLanguage") or {}).get("name") or "—"; col = PAL[sum(map(ord, lang)) % len(PAL)]
        if i: b += f'<line x1="20" y1="{y}" x2="{W-26}" y2="{y}" stroke="{INK}" stroke-opacity=".12"/>'
        b += f'<text x="24" y="{y+20}" font-size="10.5" font-weight="bold" fill="{ORANGE}">{i+1:02d}</text>'
        b += f'<text x="72" y="{y+20}" font-size="11.5" font-weight="bold" fill="{INK}">{esc(trunc(r["name"], 30))}</text>'
        b += f'<text x="330" y="{y+20}" font-size="10" fill="{INK}" opacity=".75">{esc(trunc(r.get("description") or "no briefing yet", 42))}</text>'
        b += f'<circle cx="595" cy="{y+16}" r="4.5" fill="{col}" stroke="{INK}" stroke-width="1"/><text x="606" y="{y+20}" font-size="10" fill="{INK}">{esc(trunc(lang, 15))}</text>'
        b += f'<text x="776" y="{y+20}" text-anchor="end" font-size="10" fill="{INK}" opacity=".7">{esc(ago(r.get("pushedAt","")))}</text>'
    return card(h, "QUEST_BOARD.exe", b, f"{s['repos']} public quests")

def skills(s):
    items = sorted(s["langs"].items(), key=lambda kv: -kv[1])[:5]; tot = sum(v for _, v in items) or 1; h = 56 + max(1, len(items))*28 + 14
    b = ""
    for i, (n, v) in enumerate(items):
        y = 46 + i*28; p = v/tot
        b += f'<text x="24" y="{y+10}" font-size="11" font-weight="bold" fill="{INK}">{esc(trunc(n, 18))}</text>'
        b += f'<rect x="190" y="{y}" width="520" height="13" rx="4" fill="{SAND}" stroke="{INK}" stroke-width="1.5"/>'
        b += f'<rect class="bar" x="191" y="{y+1}" width="{max(3,int(518*p))}" height="11" rx="3" fill="{PAL[i%len(PAL)]}" style="animation-delay:{i*.15}s"/>'
        b += f'<text x="776" y="{y+10}" text-anchor="end" font-size="10.5" fill="{INK}">{p*100:.1f}%</text>'
    if not items: b = f'<text x="24" y="66" font-size="11" fill="{INK}">no public code yet</text>'
    return card(h, "INVENTORY.exe", b, "top languages")

def streaks(days):
    cnt = [d["contributionCount"] for d in days]; today = dt.date.today().isoformat()
    if days and days[-1]["date"] >= today and cnt[-1] == 0: cnt = cnt[:-1]
    cur = 0
    for c in reversed(cnt):
        if c > 0: cur += 1
        else: break
    best = run = 0
    for c in cnt:
        run = run + 1 if c > 0 else 0; best = max(best, run)
    return cur, best

def activity(s):
    days = s["days"][-182:]; cur, best = streaks(s["days"]); mx = max([d["contributionCount"] for d in days] + [1])
    wk = [days[i:i+7] for i in range(0, len(days), 7)]
    b = f'<text x="24" y="46" font-size="9" font-weight="bold" fill="{INK}" opacity=".55" letter-spacing="1.5">LAST 26 WEEKS</text>'
    for x, col in enumerate(wk):
        for y, d in enumerate(col):
            c = d["contributionCount"]; lvl = 0 if c == 0 else 1 + min(3, int(3*c/mx)) if mx > 0 else 0
            b += f'<rect class="cell" x="{24+x*17}" y="{56+y*17}" width="14" height="14" rx="3" fill="{HEAT[lvl]}" stroke="{INK}" stroke-opacity=".25" style="animation-delay:{x*.04:.2f}s"/>'
    b += f'<text x="24" y="190" font-size="9" fill="{INK}" opacity=".6">less</text>' + ''.join(f'<rect x="{50+i*16}" y="181" width="12" height="12" rx="3" fill="{c}" stroke="{INK}" stroke-opacity=".25"/>' for i, c in enumerate(HEAT)) + f'<text x="136" y="190" font-size="9" fill="{INK}" opacity=".6">more</text>'
    for i, (lab, val, unit, col) in enumerate([("ON AIR · CURRENT STREAK", cur, "days", ORANGE), ("LONGEST STREAK", best, "days", RED), ("CONTRIBUTIONS · 1 YEAR", s["year"], "", INK)]):
        y = 52 + i*46
        b += f'<rect x="520" y="{y}" width="256" height="38" rx="5" fill="{SAND}" stroke="{INK}" stroke-width="2"/>'
        b += f'<text x="532" y="{y+15}" font-size="8.5" font-weight="bold" fill="{INK}" opacity=".6" letter-spacing="1.2">{lab}</text>'
        b += f'<text x="532" y="{y+32}" font-size="17" font-weight="bold" fill="{col}">{val}<tspan font-size="10" fill="{INK}" opacity=".7"> {unit}</tspan></text>'
    return card(212, "ACTIVITY_LOG.exe", b, "ratings")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    s = demo() if "--demo" in sys.argv else fetch(os.environ["GH_USER"], os.environ["GH_TOKEN"])
    for name, fn in [("now-showing", now_showing), ("quest-board", quest_board), ("skills", skills), ("activity", activity)]:
        open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8").write(fn(s))
    print("ok:", s["login"], "xp", xp_of(s), "repos", s["repos"])
