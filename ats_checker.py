"""Rule-based ATS checklist for SkillSync AI; not a real ATS simulator."""
import re

SECTION_ALIASES = {
    "Summary": ["summary", "professional summary", "profile", "career objective", "objective"],
    "Experience": ["experience", "work experience", "employment history", "professional experience", "internship"],
    "Education": ["education", "academic background", "educational qualifications"],
    "Skills": ["skills", "technical skills", "core competencies", "key skills", "technical competencies"],
    "Projects": ["projects", "academic projects", "personal projects", "project experience"],
    "Certifications": ["certifications", "certificates", "licenses", "training"],
}
ACTION_VERBS = {
    "achieved", "analysed", "analyzed", "automated", "built", "created",
    "delivered", "designed", "developed", "implemented", "improved",
    "increased", "launched", "led", "managed", "optimised", "optimized",
    "organized", "performed", "reduced", "resolved", "streamlined",
    "tested", "trained", "deployed",
}
KEYWORD_DICTIONARY = {
    "python", "java", "sql", "machine learning", "deep learning",
    "artificial intelligence", "data analysis", "data science",
    "communication", "leadership", "teamwork", "project management",
    "excel", "power bi", "tableau", "aws", "azure", "git", "html",
    "css", "javascript", "react", "node.js", "c++", "nlp",
    "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy",
}

def _normalise(text):
    return re.sub(r"\s+", " ", str(text or "").lower()).strip()

def _heading_found(text, aliases):
    lines = [re.sub(r"[*_#]", "", line).strip().lower().rstrip(":- ")
             for line in text.splitlines() if line.strip()]
    if any(line in aliases for line in lines):
        return True
    normalised = _normalise(text)
    return any(re.search(r"(?<!\w)" + re.escape(a) + r"(?!\w)", normalised) for a in aliases)

def _contact_checks(text):
    email = bool(re.search(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", text, re.I))
    phones = re.findall(r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)", text)
    phone = any(10 <= len(re.sub(r"\D", "", p)) <= 15 for p in phones)
    linkedin = bool(re.search(r"(?:https?://)?(?:www\.)?linkedin\.com/(?:in|pub)/[\w%-]+", text, re.I))
    return [
        {"item": "Email address", "passed": email, "detail": "Detected." if email else "No email address detected."},
        {"item": "Phone number", "passed": phone, "detail": "Possible phone number detected." if phone else "No clear phone number detected."},
        {"item": "LinkedIn profile", "passed": linkedin, "detail": "Profile URL detected." if linkedin else "No LinkedIn URL detected (optional)."},
    ]

def _section_checks(text):
    results = []
    for name, aliases in SECTION_ALIASES.items():
        found = _heading_found(text, aliases)
        results.append({"item": name, "passed": found,
                        "detail": f"{name} heading detected." if found else
                        f"No recognised {name.lower()} heading detected; an alternative heading may be used."})
    return results

def _readability_checks(text):
    words = re.findall(r"\b[\w+#.]+\b", text)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    bullets = [line for line in lines if re.match(r"^(?:[•●▪\-*]|\d+[.)])\s+", line)]
    verbs = sorted({w.lower() for w in re.findall(r"\b[A-Za-z]+\b", text) if w.lower() in ACTION_VERBS})
    return [
        {"item": "Readable text", "passed": len(words) >= 40, "detail": f"Approximately {len(words)} words extracted."},
        {"item": "Bullet points", "passed": bool(bullets), "detail": f"{len(bullets)} possible bullet/numbered lines detected."},
        {"item": "Action verbs", "passed": len(verbs) >= 2, "detail": "Detected: " + ", ".join(verbs[:8]) if verbs else "Few recognised action verbs detected."},
    ]

def _keywords(text):
    normalised = _normalise(text)
    found = {term for term in KEYWORD_DICTIONARY
             if re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", normalised)}
    return found

def _keyword_analysis(resume_text, job_description):
    if not str(job_description or "").strip():
        return {"available": False, "required_keywords": [], "matched_keywords": [],
                "missing_keywords": [], "coverage": None,
                "message": "Add a job description to check keyword overlap."}
    required = sorted(_keywords(job_description))
    matched = sorted(set(required) & _keywords(resume_text))
    missing = sorted(set(required) - set(matched))
    coverage = round(len(matched) / len(required) * 100, 2) if required else 0.0
    return {"available": True, "required_keywords": required, "matched_keywords": matched,
            "missing_keywords": missing, "coverage": coverage,
            "message": "Basic keyword overlap only; not an employer ATS ranking."}

def analyze_ats_resume(resume_text, job_description=""):
    """Return transparent checklist results for extracted resume text."""
    if not str(resume_text or "").strip():
        raise ValueError("Resume text is empty. Upload a readable PDF or DOCX file.")
    contact = _contact_checks(resume_text)
    sections = _section_checks(resume_text)
    readability = _readability_checks(resume_text)
    keyword_result = _keyword_analysis(resume_text, job_description)
    checks = contact + sections + readability
    passed = sum(bool(item["passed"]) for item in checks)
    suggestions = []
    for item in checks:
        if not item["passed"]:
            name = item["item"]
            if name == "LinkedIn profile":
                suggestions.append("Consider adding a LinkedIn URL if you maintain a profile.")
            elif name == "Readable text":
                suggestions.append("Check that the resume contains selectable text; scanned PDFs may need OCR.")
            elif name == "Bullet points":
                suggestions.append("Use concise bullet points for responsibilities and achievements.")
            elif name == "Action verbs":
                suggestions.append("Begin experience and project bullets with specific action verbs.")
            else:
                suggestions.append(f"Review the {name.lower()} section and use a clear, conventional heading.")
    if keyword_result["available"] and keyword_result["missing_keywords"]:
        suggestions.append("Review missing job-description terms and include only those that accurately reflect your experience: "
                           + ", ".join(keyword_result["missing_keywords"]) + ".")
    return {
        "checklist_score": round(passed / len(checks) * 100, 2),
        "checks_passed": passed, "checks_total": len(checks),
        "contact_checks": contact, "section_checks": sections,
        "readability_checks": readability, "keyword_analysis": keyword_result,
        "suggestions": suggestions,
        "disclaimer": (
            "This is a basic rule-based resume checklist, not a test against a real employer's ATS. "
            "Extracted text alone cannot reliably assess visual layout, tables, columns, graphics, "
            "headers, footers, or employer-specific parsing rules."
        ),
    }

if __name__ == "__main__":
    demo = """Muthu muthu@example.com +91 9876543210
    https://www.linkedin.com/in/example
    PROFESSIONAL SUMMARY
    Computer Science student with Python and machine learning experience.
    EDUCATION
    Bachelor of Engineering
    SKILLS
    Python SQL Machine Learning Pandas
    PROJECTS
    - Developed a resume analysis application.
    - Implemented text processing using Python.
    """
    result = analyze_ats_resume(demo, "Python SQL machine learning data analysis")
    print("ATS checklist:", result["checklist_score"], "%")
    print("Passed:", result["checks_passed"], "/", result["checks_total"])
    for suggestion in result["suggestions"]:
        print("-", suggestion)
