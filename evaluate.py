import json
import argparse
from pathlib import Path

def evaluate(labels, predictions, tolerance=0.5):
    fields = ["name", "email", "years_experience"]
    scores = {field: 0 for field in fields}

    skill_tp = 0
    skill_fp = 0
    skill_fn = 0
    total = len(labels)

    for filename, expected in labels.items():
        actual = predictions.get(filename, {})

        for field in fields:
            predicted = actual.get(field)

            if field == "name":
                correct = (predicted or "").strip().lower() == (expected[field] or "").strip().lower()
            elif field == "email":
                correct = (
                    (predicted or "").lower() == (expected[field] or "").lower()
                )
            else:
                correct = (
                    predicted is not None
                    and abs(float(predicted) - float(expected[field])) <= tolerance
                )

            scores[field] += int(correct)

        expected_skills = set(expected.get("skills", []))
        predicted_skills = set(actual.get("skills", []))

        skill_tp += len(expected_skills & predicted_skills)
        skill_fp += len(predicted_skills - expected_skills)
        skill_fn += len(expected_skills - predicted_skills)

    print("\n========== EVALUATION RESULTS ==========")
    print(f"Resumes evaluated: {total}\n")

    for field in fields:
        accuracy = scores[field] / total * 100
        print(f"{field}: {scores[field]}/{total} ({accuracy:.2f}%)")

    precision = skill_tp / (skill_tp + skill_fp) if skill_tp + skill_fp else 0
    recall = skill_tp / (skill_tp + skill_fn) if skill_tp + skill_fn else 0
    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    print("\nSkills evaluation:")
    print(f"True positives: {skill_tp}")
    print(f"False positives: {skill_fp}")
    print(f"False negatives: {skill_fn}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"F1 score: {f1:.4f}")

    print("\n========== RESUME-WISE COMPARISON ==========")

    for filename, expected in labels.items():
        actual = predictions.get(filename, {})
        print(f"\n{filename}: {expected['name']}")
        for field in fields:
            print(f"  {field}: Expected={expected[field]} | Predicted={actual.get(field)}")

        print(f"  Expected skills: {expected['skills']}")
        print(f"  Predicted skills: {actual.get('skills', [])}")

def main():
    from extractor import extract_resume

    parser = argparse.ArgumentParser()
    parser.add_argument("--whole-resume-skills", action="store_true",
                        help="Experiment: search the whole resume for skills")
    args = parser.parse_args()

    with open("data/labels.json") as f:
        labels = json.load(f)

    predictions = {
        name: extract_resume(Path("data/resumes") / name, args.whole_resume_skills)
        for name in labels
    }

    dev = {k: v for k, v in labels.items() if int(k[:2]) <= 15}
    test = {k: v for k, v in labels.items() if int(k[:2]) > 15}

    if dev:
        print("\n##### DEV SET (01-15) #####")
        evaluate(dev, predictions)
    if test:
        print("\n##### TEST SET (16-25) #####")
        evaluate(test, predictions)

if __name__ == "__main__":
    main()
