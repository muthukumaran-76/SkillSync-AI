# SkillSync AI – Model Evaluation Report

## 1. Introduction

The purpose of this evaluation is to assess the performance of
the SkillSync AI resume and job matching system.

Three matching approaches were evaluated:
- TF-IDF
- Sentence Transformers
- Combined Matching Model

The evaluation also examined how the system handles
different resume and job description inputs.

## 2. Evaluation Dataset

An initial dataset containing six test cases was created.

The dataset included:
- Three relevant resume and job description pairs.
- Three unrelated resume and job description pairs.

Each test case was assigned an expected label:
- 1 – Relevant match
- 0 – Unrelated match

## 3. Evaluation Methodology

The system calculated three matching scores:

1. TF-IDF similarity
2. Semantic similarity using Sentence Transformers
3. Skill coverage based on extracted technical skills

The combined score used the following experimental weights:

- TF-IDF: 20%
- Semantic similarity: 40%
- Skill coverage: 40%

A provisional threshold of 50% was used
to classify a test case as a match.

The evaluation used Accuracy, Precision, Recall and F1 Score.

## 4. Model Evaluation Results

| Metric | TF-IDF | Sentence Transformers | Combined Model |
|---|---:|---:|---:|
| Accuracy | 83.33% | 100% | 100% |
| Precision | 100% | 100% | 100% |
| Recall | 66.67% | 100% | 100% |
| F1 Score | 80% | 100% | 100% |

## 5. Edge-Case Testing

Five edge cases were tested.

| Test Case | Result |
|---|---|
| Empty resume | Correctly rejected |
| Empty job description | Correctly rejected |
| Unrelated resume | 0% skill coverage |
| One matching skill out of five | 20% skill coverage |
| All five required skills present | 100% skill coverage |

All five tests produced the expected results.

## 6. Observations

- TF-IDF identified most relevant cases but missed one
  relevant test case using the provisional threshold.
- Sentence Transformers correctly classified all six
  initial test cases.
- The Combined Model also correctly classified all six
  initial test cases.
- Skill extraction identified matching and missing skills
  in the tested examples.
- Input validation handled empty inputs correctly.

## 7. Limitations

- The evaluation dataset contains only six examples.
- The dataset is artificially constructed and limited.
- The 50% classification threshold is provisional.
- The combined scoring weights are experimental.
- The rule-based skill dictionary may miss skills
  expressed using unfamiliar terms.
- The results do not establish real-world hiring accuracy.

## 8. Future Improvements

- Expand the evaluation dataset with diverse resumes
  and job descriptions.
- Test with real-world labelled examples.
- Evaluate different classification thresholds.
- Improve technical skill extraction.
- Validate the combined scoring weights.
- Perform more extensive model evaluation.

## 9. Conclusion

The initial evaluation demonstrates that SkillSync AI
can compare resumes with job descriptions, identify
matching and missing skills, and handle the tested
edge cases.

Sentence Transformers and the Combined Model achieved
100% on the initial six-case evaluation.

However, a larger and more diverse labelled dataset
is required before drawing conclusions about
real-world performance.