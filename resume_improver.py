
# SkillSync AI - Resume Improvement Engine

import re


# 1. Check whether a resume contains a particular section

def check_section(resume_text, keywords):

    text = resume_text.lower()

    return any(
        re.search(r'(?<!\w)' + re.escape(keyword.lower()) + r'(?!\w)', text)
        for keyword in keywords
    )


# 2. Analyse resume and generate suggestions

def generate_resume_suggestions(resume_text):

    suggestions = []

    if not resume_text or not resume_text.strip():
        return ["Unable to analyse an empty resume."]

    # Check professional summary

    has_summary = check_section(
        resume_text,
        ["professional summary", "career objective", "profile summary", "objective"]
    )

    if not has_summary:

        suggestions.append({
            "section": "Professional Summary",
            "issue": "Professional summary or career objective was not detected.",
            "suggestion": "Add a short introduction describing your education, technical strengths and career interests."
        })

    # Check technical skills

    has_skills = check_section(
        resume_text,
        ["skills", "technical skills", "technical expertise"]
    )

    if not has_skills:

        suggestions.append({
            "section": "Technical Skills",
            "issue": "A dedicated skills section was not detected.",
            "suggestion": "Add a technical skills section containing your relevant programming languages, tools and technologies."
        })

    # Check projects

    has_projects = check_section(
        resume_text,
        ["projects", "academic projects", "personal projects"]
    )

    if not has_projects:

        suggestions.append({
            "section": "Projects",
            "issue": "A projects section was not detected.",
            "suggestion": "Include relevant academic or personal projects and explain your contribution."
        })

    # Check education

    has_education = check_section(
        resume_text,
        ["education", "academic qualification", "educational background"]
    )

    if not has_education:

        suggestions.append({
            "section": "Education",
            "issue": "An education section was not detected.",
            "suggestion": "Add your degree, institution and graduation details."
        })

    # Check internship or work experience

    has_experience = check_section(
        resume_text,
        ["experience", "internship", "work history", "employment"]
    )

    if not has_experience:

        suggestions.append({
            "section": "Experience",
            "issue": "An internship or work experience section was not detected.",
            "suggestion": "If you have relevant experience, include your role, organisation and responsibilities. If you are a fresher, highlight academic projects instead."
        })

    # Check certifications

    has_certifications = check_section(
        resume_text,
        ["certifications", "certificates", "courses"]
    )

    if not has_certifications:

        suggestions.append({
            "section": "Certifications",
            "issue": "A certifications or courses section was not detected.",
            "suggestion": "Include relevant courses and certifications you have actually completed."
        })

    # Check for measurable achievements

    has_metrics = bool(
        re.search(r'\b\d+(?:\.\d+)?\s*(?:%|percent|users|records|datasets|hours|minutes)\b',
                  resume_text.lower())
    )

    if not has_metrics:

        suggestions.append({
            "section": "Achievements",
            "issue": "No obvious measurable results were detected.",
            "suggestion": "Where possible, include genuine numbers that demonstrate your project outcomes or contributions."
        })

    return suggestions


# 3. Test the resume improvement engine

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
    Sentiment Analysis using Machine Learning.
    """

    results = generate_resume_suggestions(sample_resume)

    print("\n===== SKILLSYNC AI - RESUME IMPROVEMENT REPORT =====")

    if results:

        for index, result in enumerate(results, start=1):

            print(f"\n{index}. {result['section']}")

            print("Issue:", result["issue"])

            print("Suggestion:", result["suggestion"])

            print("-" * 60)

    else:

        print("\nNo improvement suggestions generated.")
