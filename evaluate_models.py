# SkillSync AI - Model Evaluation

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

tfidf_predictions = []
semantic_predictions = []
combined_predictions = []


# 2. Evaluate each test case
for _, row in data.iterrows():

    resume = row["resume_text"]
    job = row["job_description"]

    tfidf_score = calculate_tfidf_match(resume, job)

    semantic_score = calculate_semantic_similarity(resume, job)

    _, _, skill_score = calculate_skill_match(resume, job)

    combined_score = calculate_combined_score(
        tfidf_score,
        semantic_score,
        skill_score
    )

    # Provisional threshold for initial testing
    tfidf_predictions.append(1 if tfidf_score >= 50 else 0)
    semantic_predictions.append(1 if semantic_score >= 50 else 0)
    combined_predictions.append(1 if combined_score >= 50 else 0)

    print("\nTest Case:", row["id"])
    print("TF-IDF:", tfidf_score)
    print("Semantic:", semantic_score)
    print("Skill Coverage:", skill_score)
    print("Combined Score:", combined_score)


# 3. Calculate evaluation metrics
def evaluate_model(model_name, predictions):

    print("\n==========", model_name, "==========")

    print("Accuracy:",
          round(accuracy_score(expected, predictions) * 100, 2), "%")

    print("Precision:",
          round(precision_score(expected, predictions, zero_division=0) * 100, 2), "%")

    print("Recall:",
          round(recall_score(expected, predictions, zero_division=0) * 100, 2), "%")

    print("F1 Score:",
          round(f1_score(expected, predictions, zero_division=0) * 100, 2), "%")


# 4. Compare all models
evaluate_model("TF-IDF", tfidf_predictions)

evaluate_model("Sentence Transformers", semantic_predictions)

evaluate_model("Combined Model", combined_predictions)