
import re
from resume_parser import extract_resume_text


# 1. Abbreviation mapping
skill_aliases = {
    "AI": "Artificial Intelligence",
    "ML": "Machine Learning",
    "NLP": "Natural Language Processing",
    "DL": "Deep Learning",
    "DBMS": "Database Management System"
}


# 2. Skills organised by category
skill_categories = {

    "Programming Languages": [
    "Python", "Java", "C++",
    "JavaScript", "TypeScript", "C#",
    "PHP", "Go"
   ],

    "AI and Machine Learning": [
        "Machine Learning", "Deep Learning",
        "Artificial Intelligence",
        "Computer Vision", "TensorFlow",
        "PyTorch", "Scikit-learn", "Keras"
    ],

    "Data Science": [
        "Data Science", "Pandas", "NumPy",
        "Matplotlib", "Seaborn",
        "Power BI", "Tableau", "Excel"
    ],

    "Web Development": [
        "HTML", "CSS", "React",
        "Node.js", "Flask", "Django",
        "Angular", "Bootstrap", "REST API"
    ],

    "Databases": [
        "SQL", "MySQL", "PostgreSQL",
        "MongoDB", "SQLite", "Oracle"
    ],

    "Cloud and DevOps": [
        "AWS", "Azure", "Google Cloud",
        "Docker", "Kubernetes", "Git",
        "GitHub", "Jenkins", "Linux"
    ]
}


# 3. Combine all skills
skill_dictionary = [
    skill
    for category_skills in skill_categories.values()
    for skill in category_skills
]


# 4. Extract skills
def extract_skills(resume_text):

    found_skills = []
    text = resume_text.lower()

    # Find full skill names
    for skill in skill_dictionary:

        pattern = r'(?<!\w)' + re.escape(skill.lower()) + r'(?!\w)'

        if re.search(pattern, text):
            found_skills.append(skill)

    # Find abbreviations and add their full forms
    for alias, full_form in skill_aliases.items():

        pattern = r'(?<!\w)' + re.escape(alias.lower()) + r'(?!\w)'

        if re.search(pattern, text):
            found_skills.append(full_form)

    # Remove duplicates
    unique_skills = list(dict.fromkeys(found_skills))

    return unique_skills


# 5. Test resume extraction only when this file runs directly
if __name__ == "__main__":

    resume_text = extract_resume_text("sample_resume_2.docx")

    if resume_text:

        skills = extract_skills(resume_text)

        print("\nExtracted Technical Skills:")

        if skills:
            for skill in skills:
                print("-", skill)
        else:
            print("No technical skills found.")

        print("\nTotal skills found:", len(skills))

    else:
        print("Resume could not be processed.")
