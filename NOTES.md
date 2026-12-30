# Notes

## Approach
I went with rules instead of an LLM because they are easier to implement and give consistent results. They don't need an API key or cost anything to run. I can also easily understand and change how the extraction works.

An LLM might sometimes pick up information that isn't actually present in the resume. However, rule-based extraction also has limitations. It might fail when it comes across an unfamiliar format or a date style that I haven't accounted for.

## Labelling rules
- If someone worked at two companies during the same period, I counted that time only once.
- Internships are not included. I exclude entries containing the whole word "intern".
- I treated "Present" as December 2026 so that the results stay consistent.
- If only years are mentioned, like 2021–2023, I assume January for both the starting and ending years. So, the duration is 2 years.
- For month-based date ranges, I count both the starting and ending months (+1).
- If the experience mentioned in the resume doesn't match the employment dates, I use the dates for calculation. If no dates are available, I use the experience stated in the resume.

## Decisions

### Skill extraction
I created a predefined list of technical skills and included common variations of their names. For example, the system recognises both "ML" and "Machine Learning".

I rejected taking every word under the Skills section because that could also pick up unrelated terms like "hardworking" or "good communication".

I search the Skills section first. If the resume doesn't have one, I look through the entire resume. One limitation is that skills missing from my predefined list might not get detected.

### Merging experience
I merged employment dates instead of simply adding the duration of each job because that could count the same period twice.

For example, if someone worked at one company from 2021–2023 and another from 2022–2024, adding both would give 4 years. But the actual experience is only 3 years.

One limitation is that two part-time jobs happening at the same time would also be counted as one period of experience.

## Evaluation set

I used an AI tool to generate 25 synthetic resumes from one sample format, so they initially shared a similar structure. I then edited them to include cases that could challenge the extraction rules:

- Overlapping jobs: 02 and 17
- Internships: 04, 07 and 23
- Year-only dates: 06 and 23
- MM/YYYY dates and "till date": 09
- A stated "8+ years" that does not match the employment dates: 10
- A fresher: 08
- Missing email: 11
- An email written with "[at]": 04
- An email containing "+" at the bottom: 12
- A "RESUME" heading with an all-caps name: 03
- "Curriculum Vitae" with a middle initial: 21
- No Skills section: 05 and 19
- A bulleted "Tools & Technologies" section: 25

I split the resumes into a development set (01–15) and a test set (16–25). I wrote the expected labels by hand. One limitation is that I had already seen the extractor's output for resumes 06–25 before labelling them, so the test set was not completely blind.

## Results

The main approach searches the Skills section when one is present and falls back to the whole resume when there is no Skills section.

| Field | Dev (01–15) | Test (16–25) |
|---|---:|---:|
| Name | 15/15 | 10/10 |
| Email | 15/15 | 10/10 |
| Years (±0.5) | 15/15 | 10/10 |
| Skills P / R / F1 | 1.00 / 0.90 / 0.95 | 1.00 / 0.87 / 0.93 |

The perfect name, email and experience scores most likely reflect the clean synthetic data and should not be taken as evidence of perfect accuracy on real-world resumes. Skill recall is lower because some skills in the resumes are missing from the predefined dictionary.

## 5 worst failures

| Resume | Skills missed | Main reason |
|---|---|---|
| 12 | React, HTML, CSS, Node.js | These web-development skills are missing from the predefined list. |
| 08 | Excel, Tableau | These tools are missing from the predefined list. |
| 18 | Excel, Tableau | These tools are missing from the predefined list. |
| 24 | Excel, Tableau | These tools are missing from the predefined list. |
| 02 and 20 | Excel, Tableau | These tools are missing from the predefined list. |

Four of the five failure groups share the same cause: Excel and Tableau are not included in the skill dictionary. This shows that the list is too focused on ML and data skills and does not cover some common BI tools.

## Failed experiment

I tested searching the entire resume for skills instead of using the Skills-section-first approach.

| Skills search | Dev P / R / F1 | Test P / R / F1 |
|---|---|---|
| Skills section first | 1.000 / 0.898 / 0.946 | 1.000 / 0.868 / 0.929 |
| Whole resume | 0.924 / 0.898 / 0.911 | 0.983 / 0.868 / 0.922 |

Recall did not change because the missed skills were not in the predefined list. Searching more text could not find skills that the dictionary did not contain.

Precision fell because terms in job titles, company names and education entries were also matched. Examples included "AI Engineer", "LanguageLoop AI" and "M.Tech in Artificial Intelligence". These matches were not intended skill entries and were counted as false positives. The experiment showed that searching the whole resume reduced precision without improving recall.

## What's wrong or unfinished

- The predefined skill list is relatively small and focused on ML and data. It misses some web-development and BI tools, such as React, Excel and Tableau.
- Date ranges anywhere in the resume can be counted as work experience. An education period such as "2016–2020" could therefore be incorrectly included.
- The resumes are synthetic and relatively clean, and one person wrote all the labels. The results may not reflect performance on varied real-world resumes or independent annotations.

## With another day

- Use a larger public skills list instead of relying only on a manually created dictionary.
- Restrict experience-date extraction to the Experience section.
- Test on harder and more realistic resumes with varied layouts and formatting.
- Compare the rule-based extractor with a small local LLM for skill extraction using the same evaluation set.

## Use of AI

I used AI assistants (ChatGPT and Claude) throughout this task. They guided me through building the pipeline step by step, explained concepts, generated the initial synthetic resumes, drafted most of the code and parts of these notes, and helped me debug. I made the design decisions, edited the resumes to add hard cases, wrote the labels by hand, ran the evaluation and the failed experiment, and checked the results against the resumes.

## Tests

The test suite covers overlapping employment periods, obfuscated and missing emails, name extraction around headings, internship exclusion, year-only date ranges and skills extraction.

The current test run passes all 7 tests.
