
# SkillSync AI - Threshold Analysis

import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

from combined_matcher import (
    calculate_tfidf_match,
    calculate_semantic_similarity,
    calculate_skill_match,
    calculate_combined_score
)

# 1. Load evaluation dataset
data = pd.read_csv("evaluation_dataset.csv")

expected = data["expected_match"].tolist()

# Store scores from all matching methods
scores = {
    "TF-IDF": [],
    "Sentence Transformers": [],
    "Combined Model": []
}

# 2. Calculate matching scores
print("\nCalculating model scores...")

for _, row in data.iterrows():

    resume = row["resume_text"]
    job = row["job_description"]

    tfidf_score = calculate_tfidf_match(resume, job)

    semantic_score = calculate_semantic_similarity(
        resume, job
    )

    _, _, skill_score = calculate_skill_match(
        resume, job
    )

    combined_score = calculate_combined_score(
        tfidf_score,
        semantic_score,
        skill_score
    )

    scores["TF-IDF"].append(tfidf_score)
    scores["Sentence Transformers"].append(semantic_score)
    scores["Combined Model"].append(combined_score)


# 3. Define thresholds
thresholds = [40, 50, 60, 70]

# 4. Evaluate each model at each threshold
results = []

for model_name, model_scores in scores.items():

    for threshold in thresholds:

        predictions = [
            1 if score >= threshold else 0
            for score in model_scores
        ]

        accuracy = accuracy_score(
            expected, predictions
        ) * 100

        precision = precision_score(
            expected, predictions, zero_division=0
        ) * 100

        recall = recall_score(
            expected, predictions, zero_division=0
        ) * 100

        f1 = f1_score(
            expected, predictions, zero_division=0
        ) * 100

        results.append({
            "Model": model_name,
            "Threshold": threshold,
            "Accuracy": round(accuracy, 2),
            "Precision": round(precision, 2),
            "Recall": round(recall, 2),
            "F1 Score": round(f1, 2)
        })


# 5. Display results
results_df = pd.DataFrame(results)

print("\n========== THRESHOLD ANALYSIS ==========")

print(
    results_df.to_string(index=False)
)

# 6. Save results
results_df.to_csv(
    "threshold_analysis_results.csv",
    index=False
)

print("\nThreshold analysis saved successfully!")
print("File: threshold_analysis_results.csv")
