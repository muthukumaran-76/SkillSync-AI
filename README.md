# SkillSync AI – Intelligent Resume Analysis, Job Matching and Career Recommendation System

SkillSync AI is an AI-powered web application designed to analyze resumes, compare them with job descriptions, identify skill gaps, and recommend suitable career opportunities and learning paths.

The system combines Natural Language Processing (NLP), Machine Learning, and Semantic Similarity techniques to help job seekers understand how well their resumes match their desired roles.

## 🚀 Key Features

- **Resume Parsing:** Extracts text from PDF and DOCX resumes.
- **Skill Extraction:** Identifies technical skills from resume content.
- **Job Description Analysis:** Extracts required skills from job descriptions.
- **Resume–Job Matching:** Combines TF-IDF, semantic similarity, and skill matching to calculate a matching score.
- **Skill Gap Analysis:** Identifies matching and missing skills.
- **Career Recommendations:** Suggests suitable job roles based on extracted skills.
- **Learning Recommendations:** Recommends learning topics and resources for missing skills.
- **Resume Improvement:** Provides suggestions to improve resume content.
- **Analysis History:** Stores previous analysis results using SQLite.
- **PDF Report Generation:** Generates downloadable reports containing analysis scores, charts, skill gaps, and learning recommendations.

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

*Note: These weights are experimental and the system's scores should not be interpreted as actual hiring probabilities or guaranteed ATS scores.*


## 🏛️ System Architecture

The following architecture illustrates the workflow of SkillSync AI, from resume upload to analysis results and career recommendations.

```mermaid
flowchart TD
    A["User"] --> B["Streamlit Web Application"]

    B --> C["Resume Upload (PDF / DOCX)"]
    B --> D["Job Description Input"]

    C --> E["Resume Parser"]
    E --> F["Text Preprocessing"]

    D --> G["Job Description Analyzer"]
    F --> H["Skill Extraction"]
    G --> I["Required Skills"]
    H --> J["Resume Skills"]

    F --> K["Combined Matching Engine"]
    I --> K
    J --> K

    K --> L["TF-IDF Matching"]
    K --> M["Semantic Similarity"]
    K --> N["Skill Matching"]

    L --> O["Combined Match Score"]
    M --> O
    N --> O

    O --> P["Analysis Dashboard"]
    P --> Q["Skill Gap Analysis"]
    P --> R["Career Recommendations"]
    P --> S["Learning Recommendations"]
    P --> T["Resume Improvement"]
    P --> U["PDF Report Generation"]

    P --> V[("SQLite Analysis History")]
```


## 🏗️ Project Structure

```text
SkillSync-AI/
│
├── app.py
├── combined_matcher.py
├── job_analyzer.py
├── resume_parser.py
├── skill_extractor.py
├── resume_improver.py
├── recommendation_engine.py
├── history_manager.py
│
├── semantic_matcher.py
├── tfidf_matcher.py
├── text_preprocessor.py
├── nlp_basics.py
├── nlp_advanced.py
├── similarity_basics.py
├── tfidf_basics.py
│
├── evaluation_dataset.csv
├── evaluate_models.py
├── evaluation_visualization.py
├── edge_case_testing.py
├── evaluation_report.md
├── model_performance_comparison.html
│
├── sample_resume.pdf
├── sample_resume.docx
├── sample_resume_2.docx
├── sample_resume_unrelated.docx
├── sample_job.txt
├── sample_job_2.txt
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

## 📊 Model Evaluation

The project includes an evaluation dataset and scripts to compare different matching approaches.

The initial evaluation was conducted using six constructed test cases, including relevant and unrelated resume–job description pairs.

The preliminary results are documented in `evaluation_report.md`.

*Note: The initial evaluation is small and does not establish real-world performance. Further testing with larger and more diverse datasets is required.*

## 🔮 Future Enhancements

- Advanced ATS compatibility checking.
- Job-specific resume improvement.
- Grammar and writing suggestions.
- Action-verb recommendations.
- Improved skill extraction.
- Larger real-world evaluation datasets.
- Multiple candidate profiles.
- AI-powered mock interview preparation.

## 👨‍💻 Author

**Muthukumaran**

GitHub: https://github.com/muthukumaran-76

## 📄 License

This project is currently available for educational and portfolio demonstration purposes. A formal open-source license has not yet been added.
