# Resume field extractor

A rule-based tool that reads a plain-text resume and returns the name, email, total years of experience and skills as JSON, evaluated on 25 hand-labelled resumes.

## Setup
Tested with Python 3.14.
```bash
git clone https://github.com/zk25/resume-extractor.git
cd resume-extractor
pip install -r requirements.txt
```

## Reproduce the evaluation (one command)
```bash
python evaluate.py
```
Prints scores per field for the dev set (01–15) and the held-out test set (16–25), then a comparison for each resume.

## Failed experiment
```bash
python evaluate.py --whole-resume-skills
```
Searches the whole resume for skills instead of the Skills section. Results are in NOTES.md.

## Run the extractor on its own
```bash
python extractor.py
```
Writes the predictions for every resume to `predictions.json`.

## Tests
```bash
python -m pytest -q
```

## Files
- `extractor.py`: extracts the four fields from a resume
- `evaluate.py`: compares the predictions with the hand-written labels
- `skills.json`: the skill list, with alternative spellings
- `data/resumes/`: the 25 synthetic resumes
- `data/labels.json`: the hand-written answers
- `tests/`: unit tests
- `NOTES.md`: approach, decisions, results, failures and limitations
