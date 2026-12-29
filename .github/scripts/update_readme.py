from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
EXT = {
    ".py": "Python", ".java": "Java", ".cpp": "C++", ".cc": "C++",
    ".c": "C", ".js": "JavaScript", ".ts": "TypeScript", ".go": "Go",
    ".rs": "Rust", ".cs": "C#", ".kt": "Kotlin", ".swift": "Swift",
}
PLATFORMS = {
    "leetcode": "LeetCode", "gfg": "GeeksforGeeks",
    "hackerrank": "HackerRank", "codechef": "CodeChef",
    "codeforces": "Codeforces", "codingninjas": "Coding Ninjas",
    "atcoder": "AtCoder",
}
DIFFICULTIES = {"easy": "Easy", "medium": "Medium", "hard": "Hard"}


def read_text(path):
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return ""


def source_files(folder):
    return sorted(
        path for path in folder.iterdir()
        if path.is_file() and path.suffix.lower() in EXT
    )


def get_difficulty(readme, folder):
    match = re.search(
        r"\bDifficulty\s*[:|]\s*(Easy|Medium|Hard)\b"
        r"|<h3[^>]*>\s*(Easy|Medium|Hard)\s*</h3>",
        readme, re.IGNORECASE,
    )
    if match:
        return next(value for value in match.groups() if value).title()
    for part in reversed(folder.parts[:-1]):
        if part.lower() in DIFFICULTIES:
            return DIFFICULTIES[part.lower()]
    return "Unspecified"


def get_title(folder_name, readme):
    # Prefer the actual title in a problem README; fall back to the folder name.
    match = re.search(r"<h2[^>]*>\s*(?:<a[^>]*>)?\s*(.*?)\s*(?:</a>)?\s*</h2>", readme, re.I | re.S)
    if match:
        title = re.sub(r"<[^>]+>", "", match.group(1))
        title = re.sub(r"^\s*\d+\.\s*", "", title).strip()
        if title:
            return title
    match = re.search(r"^#\s+(.+)$", readme, re.M)
    if match:
        return match.group(1).strip()
    fallback = re.sub(r"^\d+[-_]*", "", folder_name)
    return re.sub(r"[-_]+", " ", fallback).strip().title() or folder_name


problems = []
for platform_root in sorted(
    path for path in ROOT.iterdir()
    if path.is_dir() and path.name.lower() in PLATFORMS
):
    for folder in sorted(path for path in platform_root.rglob("*") if path.is_dir()):
        files = source_files(folder)
        if not files:
            continue
        readme = read_text(folder / "README.md")
        problems.append({
            "platform": PLATFORMS[platform_root.name.lower()],
            "folder": folder.relative_to(ROOT).as_posix(),
            "title": get_title(folder.name, readme),
            "difficulty": get_difficulty(readme, folder),
            "files": files,
        })

problems.sort(key=lambda item: (
    item["platform"].lower(), item["difficulty"].lower(), item["title"].lower()
))
platform_counts = Counter(item["platform"] for item in problems)
difficulty_counts = Counter(item["difficulty"] for item in problems)
language_counts = Counter(
    EXT[path.suffix.lower()] for item in problems for path in item["files"]
)

lines = [
    "# Nitesh's Coding Solutions", "",
    "A multi-platform archive of coding problems and solutions.", "",
    "## Overview", "",
    f"- **Total problems:** {len(problems)}",
]
for platform in (
    "LeetCode", "GeeksforGeeks", "HackerRank", "CodeChef",
    "Codeforces", "Coding Ninjas", "AtCoder",
):
    lines.append(f"- **{platform}:** {platform_counts[platform]}")
lines += [
    "",
    f"- **Easy:** {difficulty_counts['Easy']} · "
    f"**Medium:** {difficulty_counts['Medium']} · "
    f"**Hard:** {difficulty_counts['Hard']} · "
    f"**Unspecified:** {difficulty_counts['Unspecified']}",
    "", "## Languages", "",
]
lines += [
    f"- **{language}:** {count} file(s)"
    for language, count in sorted(language_counts.items())
] or ["- No source files detected yet."]

lines += ["", "## Solutions by Platform", ""]
for platform in sorted({item["platform"] for item in problems}):
    lines += [
        f"### {platform}", "",
        "| Problem | Difficulty | Language(s) |",
        "|---|---|---|",
    ]
    for item in (entry for entry in problems if entry["platform"] == platform):
        languages = ", ".join(sorted({
            EXT[path.suffix.lower()] for path in item["files"]
        }))
        lines.append(
            f"| [{item['title']}]({item['folder']}/README.md) "
            f"| {item['difficulty']} | {languages} |"
        )
    lines.append("")

lines += [
    "---", "",
    f"*Last updated automatically on "
    f"{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}.*", "",
]
(ROOT / "README.md").write_text("\n".join(lines), encoding="utf-8")
print(f"Indexed {len(problems)} problems across {len(platform_counts)} platforms.")
