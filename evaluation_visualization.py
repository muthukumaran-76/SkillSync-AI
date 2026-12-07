
# SkillSync AI - Performance and Confusion Matrix Visualization

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sklearn.metrics import confusion_matrix

from combined_matcher import (
    calculate_tfidf_match,
    calculate_semantic_similarity,
    calculate_skill_match,
    calculate_combined_score
)

# 1. Latest evaluation metrics
evaluation_results = {
    "Model": [
        "TF-IDF",
        "Sentence Transformers",
        "Combined Model"
    ],
    "Accuracy": [63.33, 100.0, 100.0],
    "Precision": [100.0, 100.0, 100.0],
    "Recall": [26.67, 100.0, 100.0],
    "F1 Score": [42.11, 100.0, 100.0]
}

df = pd.DataFrame(evaluation_results)

print("\n===== MODEL PERFORMANCE COMPARISON =====")
print(df.to_string(index=False))

# 2. Performance comparison chart
chart_data = df.melt(
    id_vars="Model",
    var_name="Metric",
    value_name="Score"
)

fig = px.bar(
    chart_data,
    x="Model",
    y="Score",
    color="Metric",
    barmode="group",
    text="Score",
    title="SkillSync AI - Model Performance (30 Test Cases)",
    color_discrete_sequence=[
        "#A855F7",
        "#6366F1",
        "#22D3EE",
        "#F59E0B"
    ]
)

fig.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside",
    cliponaxis=False
)

fig.update_layout(
    template="plotly_dark",
    yaxis_title="Performance (%)",
    yaxis_range=[0, 120],
    xaxis_title="Matching Models",
    paper_bgcolor="#0B0717",
    plot_bgcolor="#0B0717",
    legend_title="Evaluation Metrics",
    title_x=0.5
)

fig.show()
fig.write_html("model_performance_comparison.html")

# 3. Load dataset and calculate predictions
data = pd.read_csv("evaluation_dataset.csv")
expected = data["expected_match"].tolist()

predictions = {
    "TF-IDF": [],
    "Sentence Transformers": [],
    "Combined Model": []
}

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

    predictions["TF-IDF"].append(
        1 if tfidf_score >= 50 else 0
    )

    predictions["Sentence Transformers"].append(
        1 if semantic_score >= 50 else 0
    )

    predictions["Combined Model"].append(
        1 if combined_score >= 50 else 0
    )

# 4. Calculate confusion matrices
fig_matrix = make_subplots(
    rows=1,
    cols=3,
    subplot_titles=list(predictions.keys()),
    horizontal_spacing=0.12
)

for index, (model_name, model_predictions) in enumerate(
    predictions.items(), start=1
):

    matrix = confusion_matrix(
        expected,
        model_predictions,
        labels=[0, 1]
    )

    heatmap = go.Heatmap(
        z=matrix,
        x=["Predicted Unrelated", "Predicted Relevant"],
        y=["Actual Unrelated", "Actual Relevant"],
        colorscale="Purples",
        showscale=(index == 3),
        text=matrix,
        texttemplate="%{text}",
        hovertemplate=(
            "Actual: %{y}<br>"
            "Predicted: %{x}<br>"
            "Count: %{z}<extra></extra>"
        )
    )

    fig_matrix.add_trace(
        heatmap,
        row=1,
        col=index
    )

fig_matrix.update_layout(
    title="SkillSync AI - Confusion Matrix Comparison",
    template="plotly_dark",
    paper_bgcolor="#0B0717",
    plot_bgcolor="#0B0717",
    height=550,
    width=1250,
    title_x=0.5
)

fig_matrix.show()

# 5. Save confusion matrix visualization
fig_matrix.write_html("confusion_matrices.html")

print("\nPerformance chart saved successfully.")
print("Confusion matrices saved as confusion_matrices.html")


# 6. Threshold Analysis Visualization

threshold_data = pd.read_csv("threshold_analysis_results.csv")

threshold_chart = px.line(
    threshold_data,
    x="Threshold",
    y="Accuracy",
    color="Model",
    markers=True,
    title="SkillSync AI - Accuracy at Different Thresholds",
    color_discrete_sequence=[
        "#A855F7",
        "#22D3EE",
        "#F59E0B"
    ]
)

threshold_chart.update_layout(
    template="plotly_dark",
    paper_bgcolor="#0B0717",
    plot_bgcolor="#0B0717",
    xaxis_title="Classification Threshold (%)",
    yaxis_title="Accuracy (%)",
    yaxis_range=[0, 105],
    title_x=0.5
)

threshold_chart.show()

threshold_chart.write_html(
    "threshold_performance.html"
)

print("\nThreshold visualization saved!")
