from pathlib import Path
import re
from collections import Counter

ROOT = Path(".")
CODE_EXTENSIONS = {
    ".py": "Python", ".java": "Java", ".cpp": "C++", ".cc": "C++",
    ".c": "C", ".js": "JavaScript", ".ts": "TypeScript",
    ".go": "Go", ".rs": "Rust", ".cs": "C#", ".kt": "Kotlin",
    ".swift": "Swift"
}
DIFFICULTIES = ("Easy", "Medium", "Hard")

def read_text(path):
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return ""

def get_difficulty(readme, fallback=None):
    patterns = [
        r"Difficulty[^>]*>\s*(Easy|Medium|Hard)\b",
        r"<h3[^>]*>\s*(Easy|Medium|Hard)\s*</h3>",
        r"\bDifficulty\s*:\s*(Easy|Medium|Hard)\b",
    ]
    for pattern in patterns:
        match = re.search(pattern, readme, re.IGNORECASE)
        if match:
            return match.group(1).title()
    return fallback or "Unspecified"

def get_title(folder_name, readme):
    # Use the stable directory name rather than possibly inconsistent copied headings.
    title = re.sub(r"^\d+[-_]*", "", folder_name)
    return re.sub(r"[-_]+", " ", title).strip().title() or folder_name

def solution_files(folder):
    return sorted(
        p for p in folder.rglob("*")
        if p.is_file() and p.suffix.lower() in CODE_EXTENSIONS
        and ".git" not in p.parts and ".github" not in p.parts
    )

problems = []
for folder in sorted(p for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith(".")):
    if folder.name == "gfg":
        for problem_dir in sorted(p for p in folder.rglob("*") if p.is_dir()):
            files = solution_files(problem_dir)
            if not files:
                continue
            readme = read_text(problem_dir / "README.md")
            relative = problem_dir.relative_to(ROOT).as_posix()
            level = problem_dir.relative_to(folder).parts[0].title()
            difficulty = get_difficulty(readme, level if level in DIFFICULTIES else None)
            problems.append({
                "platform": "GeeksforGeeks", "folder": relative,
                "title": get_title(problem_dir.name, readme),
                "difficulty": difficulty, "files": files
            })
    else:
        files = solution_files(folder)
        if not files:
            continue
        readme = read_text(folder / "README.md")
        problems.append({
            "platform": "LeetCode", "folder": folder.name,
            "title": get_title(folder.name, readme),
            "difficulty": get_difficulty(readme),
            "files": files
        })

counts = Counter(p["difficulty"] for p in problems)
platform_counts = Counter(p["platform"] for p in problems)
language_counts = Counter(
    CODE_EXTENSIONS[f.suffix.lower()] for p in problems for f in p["files"]
)
total = len(problems)

lines = [
    "# Nitesh's Coding Solutions",
    "",
    "A structured archive of coding problems solved across LeetCode and GeeksforGeeks.",
    "",
    "> Problem statements, examples, explanations (where available), and source code are kept inside each problem's folder. This index is generated automatically by GitHub Actions.",
    "",
    "## Overview",
    "",
    f"- **Total problems:** {total}",
    f"- **LeetCode:** {platform_counts['LeetCode']}",
    f"- **GeeksforGeeks:** {platform_counts['GeeksforGeeks']}",
    f"- **Easy:** {counts['Easy']} · **Medium:** {counts['Medium']} · **Hard:** {counts['Hard']} · **Unspecified:** {counts['Unspecified']}",
    "",
    "## Languages",
    "",
]
if language_counts:
    lines += [f"- **{name}:** {count} file(s)" for name, count in sorted(language_counts.items())]
else:
    lines.append("- No source files detected yet.")
lines += [
    "",
    "## Problem Index",
    "",
    "| Platform | Problem | Difficulty | Language(s) |",
    "|---|---|---:|---|",
]
for p in sorted(problems, key=lambda x: (x["platform"], x["title"].lower())):
    langs = ", ".join(sorted({CODE_EXTENSIONS[f.suffix.lower()] for f in p["files"]}))
    readme_link = f"{p['folder']}/README.md"
    lines.append(
        f"| {p['platform']} | [{p['title']}]({readme_link}) | {p['difficulty']} | {langs} |"
    )
lines += [
    "",
    "---",
    "",
    f"*Last updated automatically on {__import__('datetime').datetime.now(__import__('datetime').timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}.*",
    ""
]
(ROOT / "README.md").write_text("\n".join(lines), encoding="utf-8")
print(f"Indexed {total} problems; Easy={counts['Easy']}, Medium={counts['Medium']}, Hard={counts['Hard']}, Unspecified={counts['Unspecified']}.")
