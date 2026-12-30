
from extractor import normalize_email, extract_name, extract_experience, extract_skills


def test_overlapping_jobs_are_counted_once():
    text = (
        "Engineer, A Corp, Jan 2020 - Dec 2021\n"
        "Freelancer, B Corp, Jan 2021 - Dec 2022\n"
    )
    assert extract_experience(text) == 3.0


def test_obfuscated_email():
    assert normalize_email("john [at] mail [dot] com") == "john@mail.com"


def test_missing_email():
    assert normalize_email("Phone: +91 98765 43210") is None


def test_name_skips_resume_heading():
    assert extract_name("RESUME\nJOHN DOE\njohn@mail.com") == "JOHN DOE"


def test_internship_excluded():
    text = (
        "ML Intern, X, Jan 2020 - Jun 2020\n"
        "Engineer, Y, Jan 2021 - Dec 2021"
    )
    assert extract_experience(text) == 1.0


def test_year_only_range():
    assert extract_experience("Engineer, X, 2021 - 2023") == 2.0


def test_skills_only_from_skills_section():
    text = "AI Engineer at Acme\nSkills: Python, SQL"
    assert extract_skills(text) == ["Python", "SQL"]
