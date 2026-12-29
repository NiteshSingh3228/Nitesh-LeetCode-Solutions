from pathlib import Path
import re
from collections import Counter
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]
CODE_EXTENSIONS = {
    ".py": "Python", ".java": "Java", ".cpp": "C++", ".cc": "C++",
    ".c": "C", ".js": "JavaScript", ".ts": "TypeScript",
    ".go": "Go", ".rs": "Rust", ".cs": "C#", ".kt": "Kotlin",
    ".swift": "Swift"
}
PLATFORMS = {
    "leetcode": "LeetCode",
    "geeksforgeeks": "GeeksforGeeks",
    "codeforces": "Codeforces",
    "codingninjas": "Coding Ninjas",
    "hackerrank": "HackerRank",
    "atcoder": "AtCoder",
}
DIFFICULTIES = {"easy": "Easy", "medium": "Medium", "hard": "Hard"}

def read_text(path):
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return ""

def solution_files(folder):
    return sorted(p for p in folder.iterdir()
                  if p.is_file() and p.suffix.lower() in CODE_EXTENSIONS)

def get_difficulty(readme, folder):
    patterns = [
        r"\bDifficulty\s*[:|]\s*(Easy|Medium|Hard)\b",
        r"<h3[^>]*>\s*(Easy|Medium|Hard)\s*</h3>",
    ]
    for pattern in patterns:
        match = re.search(pattern, readme, re.IGNORECASE)
        if match:
            return match.group(1).title()
    for part in reversed(folder.parts[:-1]):
        if part.lower() in DIFFICULTIES:
            return DIFFICULTIES[part.lower()]
    return "Unspecified"

def get_title(folder_name):
    title = re.sub(r"^\d+[-_]*", "", folder_name)
    return re.sub(r"[-_]+", " ", title).strip().title() or folder_name

problems = []
for platform_dir in sorted(p for p in ROOT.iterdir()
                           if p.is_dir() and p.name.lower() in PLATFORMS):
    platform = PLATFORMS[platform_dir.name.lower()]
    for folder in sorted(p for p in platform_dir.rglob("*") if p.is_dir()):
        files = solution_files(folder)
        if not files:
            continue
        readme = read_text(folder / "README.md")
        rel = folder.relative_to(ROOT).as_posix()
        problems.append({
            "platform": platform,
            "folder": rel,
            "title": get_title(folder.name),
            "difficulty": get_difficulty(readme, folder),
            "files": files,
        })

problems.sort(key=lambda p: (p["platform"].lower(), p["title"].lower()))
platform_counts = Counter(p["platform"] for p in problems)
difficulty_counts = Counter(p["difficulty"] for p in problems)
language_counts = Counter(
    CODE_EXTENSIONS[f.suffix.lower()] for p in problems for f in p["files"]
)

lines = [
    "# Nitesh's Coding Solutions",
    "",
    "A multi-platform archive of coding problems and solutions.",
    "",
    "## Overview",
    "",
    f"- **Total problems:** {len(problems)}",
]
for key in ("LeetCode", "GeeksforGeeks", "Codeforces", "Coding Ninjas", "HackerRank", "AtCoder"):
    lines.append(f"- **{key}:** {platform_counts[key]}")
lines += [
    "",
    f"- **Easy:** {difficulty_counts['Easy']} · **Medium:** {difficulty_counts['Medium']} · **Hard:** {difficulty_counts['Hard']} · **Unspecified:** {difficulty_counts['Unspecified']}",
    "",
    "## Languages",
    "",
]
if language_counts:
    lines.extend(f"- **{lang}:** {count} file(s)" for lang, count in sorted(language_counts.items()))
else:
    lines.append("- No source files detected yet.")

lines += ["", "## Solutions by Platform", ""]
for platform in sorted(set(p["platform"] for p in problems)):
    lines += [f"### {platform}", "", "| Problem | Difficulty | Language(s) |", "|---|---|---|"]
    for p in (x for x in problems if x["platform"] == platform):
        langs = ", ".join(sorted({CODE_EXTENSIONS[f.suffix.lower()] for f in p["files"]}))
        lines.append(f"| [{p['title']}]({p['folder']}/README.md) | {p['difficulty']} | {langs} |")
    lines.append("")

lines += [
    "---",
    "",
    f"*Last updated automatically on {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}.*",
    "",
]
(ROOT / "README.md").write_text("\n".join(lines), encoding="utf-8")
print(f"Indexed {len(problems)} problems across {len(platform_counts)} platforms.")
