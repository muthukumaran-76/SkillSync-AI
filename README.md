# SkillSync AI – Intelligent Resume Analysis, Job Matching and Career Recommendation System

SkillSync AI is an AI-powered web application that analyzes resumes, compares them with job descriptions, identifies skill gaps, and recommends suitable career opportunities and learning paths.

The system combines Natural Language Processing (NLP), Machine Learning, and Transformer-based semantic similarity techniques to help job seekers understand how well their resumes align with their desired roles.


## 📸 Application Preview

![SkillSync AI Dashboard](screenshots/dashboard.png)

## 🚀 Key Features

- **Resume Parsing:** Extracts text from PDF and DOCX resumes.
- **Skill Extraction:** Identifies technical skills from resume content.
- **Job Description Analysis:** Extracts required skills and job-related information.
- **Resume–Job Matching:** Combines TF-IDF, semantic similarity, and skill matching to calculate an overall matching score.
- **Skill Gap Analysis:** Identifies matching and missing skills.
- **Career Recommendations:** Suggests suitable job roles based on extracted skills.
- **Learning Recommendations:** Recommends learning topics and resources for missing skills.
- **ATS Resume Checker:** Evaluates resumes using a rule-based checklist covering important ATS-friendly criteria.
- **Smart Resume Improvement:** Provides job-specific suggestions, action-verb recommendations, and resume formatting improvements.
- **Analysis History:** Stores previous analysis results using SQLite.
- **PDF Report Generation:** Generates downloadable reports containing matching scores, charts, skill gaps, and learning recommendations.

## 🛠️ Technologies Used

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| NLP | NLTK, TF-IDF |
| Semantic Matching | Sentence Transformers |
| Deep Learning Framework | PyTorch |
| Data Visualization | Plotly |
| Database | SQLite |
| PDF Processing | PyMuPDF |
| DOCX Processing | python-docx |
| PDF Report Generation | ReportLab |

## 🧠 Matching Methodology

SkillSync AI uses three approaches to evaluate resume relevance:

1. **TF-IDF Matching (20%):** Measures textual similarity between the resume and job description.
2. **Semantic Similarity (40%):** Uses the Sentence Transformer model `all-MiniLM-L6-v2` to identify contextual similarity.
3. **Skill Matching (40%):** Measures the coverage of required job skills found in the resume.

The weighted scores are combined to produce an overall matching score.

**Note:** These weights are experimental. The matching score is a similarity measure, not a hiring probability or guaranteed ATS score.

## 🏛️ System Architecture

The following diagram illustrates the general workflow of SkillSync AI.

```mermaid
flowchart TD
    A[Resume Upload: PDF / DOCX] --> B[Resume Text Extraction]
    C[Job Description Input] --> D[Job Description Analysis]
    B --> E[Text Processing and Skill Extraction]
    D --> F[Required Skill Extraction]
    E --> G[Resume–Job Matching]
    F --> G
    G --> H[TF-IDF Similarity]
    G --> I[Semantic Similarity]
    G --> J[Skill Coverage]
    H --> K[Combined Matching Score]
    I --> K
    J --> K
    K --> L[Skill Gap Analysis]
    L --> M[Career and Learning Recommendations]
    B --> N[ATS Resume Checker]
    B --> O[Smart Resume Improvement]
    K --> P[Analysis History and PDF Report]
```

## 📊 Model Evaluation

SkillSync AI includes an evaluation dataset and scripts to compare three matching approaches.

The latest evaluation uses **30 constructed test cases**, consisting of 15 relevant and 15 unrelated resume–job description pairs.

### Evaluation Results

| Model | Accuracy | Precision | Recall | F1-Score |
|---|---:|---:|---:|---:|
| TF-IDF | 63.33% | 100% | 26.67% | 42.11% |
| Sentence Transformer | 100% | 100% | 100% | 100% |
| Combined Model | 100% | 100% | 100% | 100% |

The project also includes confusion matrices, threshold analysis, and edge-case testing.

Evaluation files:
- `evaluation_dataset.csv`
- `evaluate_models.py`
- `evaluation_report.md`
- `evaluation_visualization.py`
- `model_performance_comparison.html`
- `confusion_matrices.html`
- `threshold_analysis_results.csv`
- `threshold_performance.html`

**Evaluation Limitation:** These results are based on a small, constructed dataset. They are preliminary and do not establish real-world performance. Larger and more diverse real-world datasets are required for reliable validation.

## 🏗️ Project Structure

```text
SkillSync-AI/
│
├── app.py
├── ats_checker.py
├── resume_parser.py
├── resume_improver.py
├── job_analyzer.py
├── skill_extractor.py
├── combined_matcher.py
├── semantic_matcher.py
├── tfidf_matcher.py
├── recommendation_engine.py
├── history_manager.py
│
├── evaluation_dataset.csv
├── evaluate_models.py
├── evaluation_visualization.py
├── evaluation_report.md
├── model_performance_comparison.html
├── confusion_matrices.html
├── threshold_analysis_results.csv
├── threshold_performance.html
│
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/muthukumaran-76/SkillSync-AI.git
```

### 2. Navigate to the project directory

```bash
cd SkillSync-AI
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your web browser.

## 🔮 Future Enhancements

- Advanced AI-powered grammar and writing improvements.
- Automated resume rewriting with user approval.
- More comprehensive ATS compatibility analysis.
- Improved skill extraction using advanced NLP techniques.
- Evaluation using larger real-world datasets.
- Support for multiple candidate profiles.
- AI-powered mock interview preparation.

## 👨‍💻 Author

**Muthukumaran**

GitHub: https://github.com/muthukumaran-76

## 📄 License

This project is currently available for educational and portfolio demonstration purposes. A formal open-source license has not yet been added.
