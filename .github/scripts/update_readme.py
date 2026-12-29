from pathlib import Path
import re
from collections import Counter
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]
EXT = {".py":"Python",".java":"Java",".cpp":"C++",".cc":"C++",".c":"C",".js":"JavaScript",".ts":"TypeScript",".go":"Go",".rs":"Rust",".cs":"C#",".kt":"Kotlin",".swift":"Swift"}
PLATFORMS = {"leetcode":"LeetCode","gfg":"GeeksforGeeks","hackerrank":"HackerRank","codechef":"CodeChef","codeforces":"Codeforces","codingninjas":"Coding Ninjas","atcoder":"AtCoder"}
DIFF = {"easy":"Easy","medium":"Medium","hard":"Hard"}
def read(p):
    try: return p.read_text(encoding="utf-8")
    except (OSError,UnicodeError): return ""
def files(d): return sorted(p for p in d.iterdir() if p.is_file() and p.suffix.lower() in EXT)
def difficulty(readme, folder):
    m=re.search(r"\\bDifficulty\\s*[:|]\\s*(Easy|Medium|Hard)\\b|<h3[^>]*>\\s*(Easy|Medium|Hard)\\s*</h3>",readme,re.I)
    if m: return next(x for x in m.groups() if x).title()
    for part in reversed(folder.parts[:-1]):
        if part.lower() in DIFF: return DIFF[part.lower()]
    return "Unspecified"
def title(name): return re.sub(r"[-_]+"," ",re.sub(r"^\\d+[-_]*","",name)).strip().title() or name
problems=[]
for root in sorted(p for p in ROOT.iterdir() if p.is_dir() and p.name.lower() in PLATFORMS):
    for folder in sorted(p for p in root.rglob("*") if p.is_dir()):
        src=files(folder)
        if src:
            rel=folder.relative_to(ROOT).as_posix()
            problems.append({"platform":PLATFORMS[root.name.lower()],"folder":rel,"title":title(folder.name),"difficulty":difficulty(read(folder/"README.md"),folder),"files":src})
problems.sort(key=lambda p:(p["platform"].lower(),p["difficulty"].lower(),p["title"].lower()))
pc=Counter(p["platform"] for p in problems); dc=Counter(p["difficulty"] for p in problems); lc=Counter(EXT[f.suffix.lower()] for p in problems for f in p["files"])
lines=["# Nitesh's Coding Solutions","","A multi-platform archive of coding problems and solutions.","","## Overview","",f"- **Total problems:** {len(problems)}"]
for k in ("LeetCode","GeeksforGeeks","HackerRank","CodeChef","Codeforces","Coding Ninjas","AtCoder"): lines.append(f"- **{k}:** {pc[k]}")
lines += ["",f"- **Easy:** {dc['Easy']} · **Medium:** {dc['Medium']} · **Hard:** {dc['Hard']} · **Unspecified:** {dc['Unspecified']}","","## Languages",""]
lines += [f"- **{k}:** {v} file(s)" for k,v in sorted(lc.items())] or ["- No source files detected yet."]
lines += ["","## Solutions by Platform",""]
for plat in sorted(set(p["platform"] for p in problems)):
    lines += [f"### {plat}","","| Problem | Difficulty | Language(s) |","|---|---|---|"]
    for p in (x for x in problems if x["platform"]==plat):
        langs=", ".join(sorted({EXT[f.suffix.lower()] for f in p["files"]}))
        lines.append(f"| [{p['title']}]({p['folder']}/README.md) | {p['difficulty']} | {langs} |")
    lines.append("")
lines += ["---","",f"*Last updated automatically on {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}.*",""]
(ROOT/"README.md").write_text("\\n".join(lines),encoding="utf-8")
print(f"Indexed {len(problems)} problems across {len(pc)} platforms.")
