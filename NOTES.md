# Notes

## Approach
I went with rules instead of an LLM because they are easier to implement and give consistent results. They don't need an API key or cost anything to run. I can also easily understand and change how the extraction works.

An LLM might sometimes pick up information that isn't actually present in the resume. However, rule-based extraction also has limitations. It might fail when it comes across an unfamiliar format or a date style that I haven't accounted for.

## Labelling rules
- If someone worked at two companies during the same period, I counted that time only once.
- Internships are not included. I identify them using words like "intern" in the job title.
- I treated "Present" as December 2026 so that the results stay consistent.
- If only years are mentioned, like 2021–2023, I assume January for both the starting and ending years. So, the duration is 2 years.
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
TODO: how I made the 25 resumes, and the dev/test split.

## Results
TODO: scores per field, for dev and test.

## 5 worst failures
TODO

## Failed experiment
TODO

## What's wrong or unfinished
TODO

## With another day
TODO

## Use of AI
TODO