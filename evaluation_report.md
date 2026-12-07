# SkillSync AI – Advanced Model Evaluation Report

## 1. Introduction

The purpose of this evaluation is to assess the performance of the SkillSync AI resume and job matching system.

Three matching approaches were evaluated:

- TF-IDF
- Sentence Transformers
- Combined Matching Model

The evaluation examined matching performance, classification errors, threshold sensitivity and edge-case handling.

## 2. Evaluation Dataset

An expanded dataset containing 30 constructed test cases was used.

Dataset distribution:

- Relevant resume and job description pairs: 15
- Unrelated resume and job description pairs: 15

The test cases covered multiple technical domains, partial skill matches and unrelated professional backgrounds.

Labels:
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

A provisional classification threshold of 50% was used for the primary model comparison.

The evaluation metrics included:

- Accuracy
- Precision
- Recall
- F1 Score

## 4. Model Performance Comparison

Results using the 50% threshold:

| Metric | TF-IDF | Sentence Transformers | Combined Model |
|---|---:|---:|---:|
| Accuracy | 63.33% | 100% | 100% |
| Precision | 100% | 100% | 100% |
| Recall | 26.67% | 100% | 100% |
| F1 Score | 42.11% | 100% | 100% |

## 5. Confusion Matrix Analysis

The confusion matrices produced the following results.

### TF-IDF

- True Negatives: 15
- False Positives: 0
- False Negatives: 11
- True Positives: 4

### Sentence Transformers

- True Negatives: 15
- False Positives: 0
- False Negatives: 0
- True Positives: 15

### Combined Model

- True Negatives: 15
- False Positives: 0
- False Negatives: 0
- True Positives: 15

The TF-IDF model missed several relevant matches, while Sentence Transformers and the Combined Model classified all 30 constructed test cases correctly.

## 6. Threshold Analysis

Four classification thresholds were evaluated: 40%, 50%, 60% and 70%.

### Accuracy Comparison

| Model | 40% | 50% | 60% | 70% |
|---|---:|---:|---:|---:|
| TF-IDF | 80% | 63.33% | 56.67% | 50% |
| Sentence Transformers | 100% | 100% | 96.67% | 80% |
| Combined Model | 100% | 100% | 93.33% | 73.33% |

The results indicate that increasing the classification threshold reduced recall and overall accuracy for the tested dataset.

The 50% threshold was retained as the provisional threshold for the current application.

These results are exploratory and do not establish an optimal real-world threshold.

## 7. Edge-Case Testing

Five edge cases were tested.

| Test Case | Result |
|---|---|
| Empty resume | Correctly rejected |
| Empty job description | Correctly rejected |
| Unrelated resume | 0% skill coverage |
| One matching skill out of five | 20% skill coverage |
| All five required skills present | 100% skill coverage |

All five tests produced the expected results.

## 8. Model Evaluation Visualizations

The following interactive HTML visualizations were generated:

1. `model_performance_comparison.html` – compares Accuracy, Precision, Recall and F1 Score.
2. `confusion_matrices.html` – displays classification results for all three models.
3. `threshold_performance.html` – illustrates accuracy changes at different classification thresholds.

These visualizations are intended for model evaluation, project documentation and presentations rather than the normal user dashboard.

## 9. Observations

- TF-IDF relies on textual similarity and missed several relevant test cases.
- Sentence Transformers performed better on the constructed examples by capturing semantic relationships.
- The Combined Model produced the same classification results as Sentence Transformers in this evaluation.
- Skill extraction helped identify matching and missing technical skills.
- Increasing the classification threshold reduced the number of relevant matches identified.
- Input validation handled empty inputs correctly.

## 10. Limitations

- The evaluation dataset contains only 30 constructed examples.
- The dataset does not represent the full diversity of real-world resumes and job descriptions.
- The 50% classification threshold is provisional.
- The combined scoring weights are experimental.
- The rule-based skill dictionary may miss skills expressed using alternative terminology.
- The semantic similarity score is not a calibrated probability of job suitability.
- The evaluation results do not establish real-world hiring accuracy.
- The 100% results for semantic and combined matching may reflect the simplicity of the constructed examples.

## 11. Future Improvements

- Evaluate a larger, independently labelled dataset.
- Include realistic resumes and job descriptions from different industries.
- Improve skill extraction and alternative terminology recognition.
- Validate classification thresholds using separate validation data.
- Investigate the combined scoring weights.
- Test additional false-positive and false-negative scenarios.
- Evaluate performance on real-world examples with appropriate privacy protection.

## 12. Conclusion

The expanded evaluation demonstrates that SkillSync AI can compare resumes with job descriptions, identify matching and missing skills, and handle the tested edge cases.

Sentence Transformers and the Combined Model achieved 100% accuracy on the 30 constructed test cases at the provisional 50% threshold. TF-IDF achieved 63.33% accuracy.

The confusion matrix and threshold analysis provided additional insight into model classification behaviour.

These results represent preliminary experimental findings. Further validation using larger and independently labelled real-world datasets is necessary before drawing conclusions about general performance or hiring suitability.
