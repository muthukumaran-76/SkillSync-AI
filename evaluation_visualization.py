# SkillSync AI - Model Evaluation Visualization

import pandas as pd
import plotly.express as px


# 1. Evaluation results from Step 2
evaluation_results = {
    "Model": [
        "TF-IDF",
        "Sentence Transformers",
        "Combined Model"
    ],

    "Accuracy": [83.33, 100.0, 100.0],
    "Precision": [100.0, 100.0, 100.0],
    "Recall": [66.67, 100.0, 100.0],
    "F1 Score": [80.0, 100.0, 100.0]
}


# 2. Convert results into DataFrame
df = pd.DataFrame(evaluation_results)

print("\n===== MODEL PERFORMANCE COMPARISON =====")
print(df.to_string(index=False))


# 3. Convert data into chart format
chart_data = df.melt(
    id_vars="Model",
    var_name="Metric",
    value_name="Score"
)


# 4. Create comparison chart
fig = px.bar(
    chart_data,
    x="Model",
    y="Score",
    color="Metric",
    barmode="group",
    text="Score",
    title="SkillSync AI - Model Performance Comparison",
    color_discrete_sequence=[
        "#A855F7",
        "#6366F1",
        "#22D3EE",
        "#F59E0B"
    ]
)


# 5. Customize chart
fig.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside"
)

fig.update_layout(
    template="plotly_dark",
    yaxis_title="Performance (%)",
    yaxis_range=[0, 120],
    xaxis_title="Matching Models",
    paper_bgcolor="#0B0717",
    plot_bgcolor="#0B0717",
    legend_title="Evaluation Metrics"
)


# 6. Display chart
fig.show()


# 7. Save chart as HTML
fig.write_html("model_performance_comparison.html")

print("\nChart saved as model_performance_comparison.html")