import re
import json
import argparse
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
SKILLS_FILE = BASE_DIR / "skills.json"

MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4,
    "may": 5, "jun": 6, "jul": 7, "aug": 8,
    "sep": 9, "oct": 10, "nov": 11, "dec": 12
}

def normalize_email(text):
    text = re.sub(r'\s*\[at\]\s*', '@', text, flags=re.I)
    text = re.sub(r'\s*\[dot\]\s*', '.', text, flags=re.I)
    match = re.search(
        r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}',
        text
    )
    return match.group(0).lower() if match else None

def extract_name(text):
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.lower() in ("resume", "curriculum vitae", "cv"):
            continue
        if "@" in line or re.search(r'\+?\d[\d\s-]{8,}', line):
            continue
        if re.search(r'^(experience|education|skills|projects)\b', line, re.I):
            continue
        return line
    return None

def parse_date(value):
    value = value.strip().lower()

    if value in ("present", "current", "till date", "to date"):
        now = datetime(2026, 12, 1)
        return now.year * 12 + now.month - 1, False

    if re.fullmatch(r'\d{1,2}/\d{4}', value):
        month, year = map(int, value.split("/"))
        return year * 12 + month - 1, False

    match = re.fullmatch(r'([a-z]{3,9})\s+(\d{4})', value)
    if match:
        month = MONTHS.get(match.group(1)[:3])
        if month is None:
            return None, False
        year = int(match.group(2))
        return year * 12 + month - 1, False

    if re.fullmatch(r'\d{4}', value):
        return int(value) * 12, True

    return None, False

DATE = r'(?:[A-Za-z]{3,9}\s+\d{4}|\d{1,2}/\d{4}|\d{4})'
END_DATE = r'(?:' + DATE + r'|Present|Current|till date|to date)'

def extract_experience(text):
    intervals = []

    pattern = re.compile(
        rf'({DATE})\s*(?:-|–|—|to)\s*({END_DATE})',
        re.I
    )

    for line in text.splitlines():
        matches = list(pattern.finditer(line))

        for match in matches:
            title = line[:match.start()].lower()

            if re.search(r"\bintern(ship)?\b", title):
                continue

            start, start_year_only = parse_date(match.group(1))
            end, end_year_only = parse_date(match.group(2))

            if start is None or end is None:
                continue

            if end_year_only:
                end_exclusive = end
            else:
                end_exclusive = end + 1

            if end_exclusive > start:
                intervals.append((start, end_exclusive))

    if intervals:
        intervals.sort()
        total_months = 0
        current_start, current_end = intervals[0]

        for start, end in intervals[1:]:
            if start <= current_end:
                current_end = max(current_end, end)
            else:
                total_months += current_end - current_start
                current_start = start
                current_end = end

        total_months += current_end - current_start
        return round(total_months / 12, 2)

    summary = re.search(
        r'(\d+(?:\.\d+)?)\+?\s+years?\s+of\s+experience',
        text,
        re.I
    )

    return float(summary.group(1)) if summary else 0.0

def extract_skills(text, search_whole=False):
    with open(SKILLS_FILE, encoding="utf-8") as f:
        skill_dictionary = json.load(f)

    lines = text.splitlines()
    section_lines = []
    in_skills = False

    for line in lines:
        stripped = line.strip()
        lower = stripped.lower()

        if re.match(r'^(skills|technical skills|tools & technologies)\s*:?\s*$', lower):
            in_skills = True
            continue

        if re.match(r'^(experience|education|projects|certifications|summary)\b', lower):
            if in_skills:
                break

        if in_skills:
            section_lines.append(stripped)

        if re.match(r'^(skills|technical skills)\s*:', lower):
            section_lines.append(stripped.split(":", 1)[1])

    search_text = text if (search_whole or not section_lines) else "\n".join(section_lines)
    search_text = search_text.lower()

    found = []

    for skill, aliases in skill_dictionary.items():
        for alias in aliases:
            pattern = r'(?<![a-z0-9+#])' + re.escape(alias.lower()) + r'(?![a-z0-9+#])'
            if re.search(pattern, search_text):
                found.append(skill)
                break

    return sorted(set(found))

def extract_resume(path, search_whole=False):
    text = Path(path).read_text(encoding="utf-8", errors="ignore")

    return {
        "name": extract_name(text),
        "email": normalize_email(text),
        "years_experience": extract_experience(text),
        "skills": extract_skills(text, search_whole)
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/resumes")
    parser.add_argument("--output", default="predictions.json")
    args = parser.parse_args()

    resume_dir = BASE_DIR / args.input
    results = {}

    for path in sorted(resume_dir.glob("*.txt")):
        results[path.name] = extract_resume(path)
        print(f"Processed: {path.name}")

    output_path = BASE_DIR / args.output
    output_path.write_text(
        json.dumps(results, indent=2),
        encoding="utf-8"
    )

    print(f"\nSaved predictions to {output_path}")

if __name__ == "__main__":
    main()
