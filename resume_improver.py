# SkillSync AI - Smart Resume Improvement Engine
# Rule-based suggestions; this module does not rewrite or verify resume claims.

import re

SECTION_ALIASES = {
    "Professional Summary": ["professional summary", "summary", "career objective", "profile summary", "professional profile", "objective", "profile"],
    "Technical Skills": ["technical skills", "skills", "technical expertise", "core competencies", "key skills", "technologies"],
    "Projects": ["projects", "academic projects", "personal projects", "project experience"],
    "Education": ["education", "academic qualification", "academic qualifications", "educational background"],
    "Experience": ["experience", "internship", "work history", "employment history", "professional experience", "work experience"],
    "Certifications": ["certifications", "certificates", "courses", "licenses", "training"],
}

ACTION_VERBS = {
    "achieved", "analysed", "analyzed", "automated", "built", "created", "delivered",
    "designed", "developed", "implemented", "improved", "increased", "launched",
    "led", "managed", "optimised", "optimized", "organised", "organized",
    "performed", "reduced", "resolved", "streamlined", "tested", "trained",
    "deployed", "evaluated", "engineered", "configured", "collaborated", "integrated"
}

WEAK_PHRASES = [
    "hard working", "hardworking", "good knowledge of", "knowledge about",
    "responsible for", "worked on", "helped with", "i am passionate", "i want to"
]

TECHNICAL_KEYWORDS = {
    "python", "java", "javascript", "c++", "sql", "html", "css",
    "machine learning", "deep learning", "artificial intelligence",
    "data analysis", "data science", "natural language processing",
    "nlp", "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy",
    "power bi", "tableau", "excel", "aws", "azure", "git", "github",
    "streamlit", "rest api", "rest apis", "react", "node.js",
    "computer vision", "opencv", "flask", "django", "docker"
}


def _normalise(text):
    return re.sub(r"\s+", " ", str(text or "").lower()).strip()


def check_section(resume_text, keywords):
    """Check for a section heading or a recognised heading phrase."""
    text = _normalise(resume_text)
    lines = [
        re.sub(r"^[#\s*_•\-]+|[*_#:\s]+$", "", line.lower()).strip()
        for line in str(resume_text or "").splitlines() if line.strip()
    ]
    aliases = [keyword.lower() for keyword in keywords]
    if any(line in aliases for line in lines):
        return True
    return any(
        re.search(r"(?<!\w)" + re.escape(keyword.lower()) + r"(?!\w)", text)
        for keyword in keywords
    )


def _add_suggestion(results, section, issue, suggestion):
    """Keep the existing app.py-compatible dictionary structure."""
    results.append({"section": section, "issue": issue, "suggestion": suggestion})


def _extract_job_keywords(job_description):
    jd = _normalise(job_description)
    return sorted(
        term for term in TECHNICAL_KEYWORDS
        if re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", jd)
    )


def generate_resume_suggestions(resume_text, job_description=""):
    """
    Generate rule-based suggestions.
    The optional job_description keeps the original one-argument call compatible.
    """
    suggestions = []
    if not resume_text or not str(resume_text).strip():
        return [{
            "section": "Resume",
            "issue": "Unable to analyse an empty resume.",
            "suggestion": "Upload a readable PDF or DOCX resume containing selectable text."
        }]

    resume = str(resume_text)
    normalised_resume = _normalise(resume)

    # 1. Check important resume sections.
    for section, aliases in SECTION_ALIASES.items():
        if not check_section(resume, aliases):
            advice = {
                "Professional Summary": "Add a short introduction describing your education, strongest relevant skills and career target.",
                "Technical Skills": "Add a clearly labelled skills section with relevant languages, tools and technologies you can use.",
                "Projects": "Include relevant academic or personal projects and explain your own contribution.",
                "Education": "List your degree, institution and expected or completed graduation date.",
                "Experience": "If you have work or internship experience, include your role and contributions. If you are a fresher, make your projects prominent instead.",
                "Certifications": "Add relevant courses or certifications you have actually completed; omit this section if you have none."
            }[section]
            _add_suggestion(suggestions, section,
                            f"A recognised {section.lower()} heading was not detected.", advice)

    # 2. Encourage genuine measurable outcomes.
    has_metrics = bool(re.search(
        r"\b\d+(?:\.\d+)?\s*(?:%|percent|users|records|datasets|hours|minutes|months|years|projects|customers|seconds)\b",
        normalised_resume
    ))
    if not has_metrics:
        _add_suggestion(
            suggestions, "Achievements", "No obvious measurable results were detected.",
            "Where accurate, add genuine numbers such as dataset size, model accuracy, time saved or number of users. Never invent metrics."
        )

    # 3. Action verbs and vague wording.
    found_verbs = sorted({
        word.lower() for word in re.findall(r"\b[A-Za-z]+\b", resume)
        if word.lower() in ACTION_VERBS
    })
    if len(found_verbs) < 2:
        _add_suggestion(
            suggestions, "Action Verbs", "Few recognised action verbs were detected.",
            "Start project and experience bullet points with specific verbs such as developed, analysed, implemented, tested or evaluated, where accurate."
        )

    weak_found = [phrase for phrase in WEAK_PHRASES if phrase in normalised_resume]
    if weak_found:
        _add_suggestion(
            suggestions, "Writing Strength",
            "Potentially vague wording was found: " + ", ".join(weak_found[:5]) + ".",
            "Replace vague phrases with a specific action, tool and outcome. Explain exactly what you built or analysed instead of saying only 'worked on'."
        )

    # 4. Bullet and resume-length clues.
    lines = [line.strip() for line in resume.splitlines() if line.strip()]
    bullet_lines = [line for line in lines if re.match(r"^(?:[•●▪\-*]|\d+[.)])\s+", line)]
    if not bullet_lines:
        _add_suggestion(
            suggestions, "Formatting", "No clear bullet-point lines were detected in the extracted text.",
            "Use concise bullet points for project contributions and responsibilities. Some Word list formatting may not appear as bullet characters in extracted text."
        )

    word_count = len(re.findall(r"\b[\w+#.-]+\b", resume))
    if word_count < 80:
        _add_suggestion(
            suggestions, "Resume Detail", f"The extracted resume contains approximately {word_count} words.",
            "Check whether important education, project, skills or experience details are missing. Add relevant information without padding the resume."
        )
    elif word_count > 900:
        _add_suggestion(
            suggestions, "Resume Length", f"The extracted resume contains approximately {word_count} words.",
            "Review whether older or repetitive details can be shortened. Keep information relevant to the target role."
        )

    # 5. Compare recognised job-description keywords with the resume.
    if str(job_description or "").strip():
        job_keywords = _extract_job_keywords(job_description)
        missing = [
            term for term in job_keywords
            if not re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", normalised_resume)
        ]
        if missing:
            _add_suggestion(
                suggestions, "Target Job Keywords",
                "Some relevant terms from the job description were not found: " + ", ".join(missing) + ".",
                "If you genuinely have these skills, include them naturally in your skills or project descriptions and show how you used them. Do not add skills you do not have."
            )
        elif job_keywords:
            _add_suggestion(
                suggestions, "Target Job Alignment",
                "The recognised technical keywords from the job description were found in the resume.",
                "Support listed skills with concrete project or experience examples, and order skills according to their relevance to the target role."
            )

    # 6. Flag a few informal headings and recommend conventional alternatives.
    alternative_headings = {
        "what i know": "Technical Skills",
        "my journey": "Experience",
        "where i studied": "Education",
        "things i've built": "Projects",
        "things i have built": "Projects"
    }
    for heading, conventional in alternative_headings.items():
        if re.search(r"(?<!\w)" + re.escape(heading) + r"(?!\w)", normalised_resume):
            _add_suggestion(
                suggestions, "ATS-Friendly Headings",
                f"The heading '{heading}' may be less conventional.",
                f"Consider using '{conventional}' so readers can identify the section more easily."
            )

    return suggestions


if __name__ == "__main__":
    sample_resume = """
    Arun Kumar
    Computer Science Student
    Career Objective:
    Interested in Python and Artificial Intelligence.
    Technical Skills:
    Python, Machine Learning, SQL, Java.
    Education:
    B.Tech Computer Science.
    Projects:
    - Developed a sentiment analysis application using Python.
    - Tested a machine learning model on a labelled dataset.
    """
    sample_job_description = """
    AI/ML Engineer: Python, Machine Learning, Deep Learning,
    Natural Language Processing, TensorFlow, PyTorch, SQL and Pandas.
    """
    results = generate_resume_suggestions(sample_resume, sample_job_description)
    print("\n===== SKILLSYNC AI - SMART RESUME IMPROVEMENT REPORT =====")
    if results:
        for index, result in enumerate(results, start=1):
            print(f"\n{index}. {result['section']}")
            print("Issue:", result["issue"])
            print("Suggestion:", result["suggestion"])
            print("-" * 60)
    else:
        print("\nNo improvement suggestions generated.")
