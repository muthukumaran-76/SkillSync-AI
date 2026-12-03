
# SkillSync AI - Personalized Recommendation Engine


# ==========================================
# 1. SKILL LEARNING DATABASE
# ==========================================

skill_learning_paths = {

    "PyTorch": {
        "description": "A deep learning framework used to build and train neural networks.",
        "topics": [
            "Introduction to PyTorch",
            "Tensors and tensor operations",
            "Building neural networks",
            "Training and evaluating models"
        ],
        "project": "Build an image classification model."
    },

    "Scikit-learn": {
        "description": "A Python library used for traditional machine learning.",
        "topics": [
            "Introduction to Scikit-learn",
            "Classification and regression",
            "Model training and testing",
            "Model evaluation"
        ],
        "project": "Build a customer churn prediction model."
    },

    "Git": {
        "description": "A version control system used to track code changes.",
        "topics": [
            "Git installation and configuration",
            "Basic Git commands",
            "Branches and merging",
            "Version control workflow"
        ],
        "project": "Track a Python project using Git."
    },

    "GitHub": {
        "description": "A platform for hosting and collaborating on code projects.",
        "topics": [
            "Creating a GitHub repository",
            "Pushing code to GitHub",
            "Writing README files",
            "Working with branches"
        ],
        "project": "Publish a machine learning project on GitHub."
    },

    "Natural Language Processing": {
        "description": "A field of AI that enables computers to process human language.",
        "topics": [
            "Text preprocessing",
            "Tokenization and lemmatization",
            "TF-IDF and text representation",
            "Text classification"
        ],
        "project": "Build a sentiment analysis application."
    }
}


# ==========================================
# 2. JOB ROLE DATABASE
# ==========================================

job_roles = {

    "Data Scientist": [
        "Python",
        "Data Science",
        "Machine Learning",
        "Pandas",
        "NumPy",
        "SQL",
        "Scikit-learn",
        "Matplotlib"
    ],

    "Machine Learning Engineer": [
        "Python",
        "Machine Learning",
        "Deep Learning",
        "TensorFlow",
        "PyTorch",
        "Scikit-learn",
        "NumPy"
    ],

    "Python Developer": [
        "Python",
        "SQL",
        "Django",
        "Flask",
        "REST API",
        "Git",
        "GitHub"
    ],

    "Data Analyst": [
        "Python",
        "SQL",
        "Pandas",
        "NumPy",
        "Excel",
        "Power BI",
        "Tableau"
    ],

    "NLP Engineer": [
        "Python",
        "Machine Learning",
        "Deep Learning",
        "Natural Language Processing",
        "TensorFlow",
        "PyTorch"
    ]
}


# ==========================================
# 3. GENERATE SKILL LEARNING RECOMMENDATIONS
# ==========================================

def generate_recommendations(missing_skills):

    recommendations = {}

    for skill in missing_skills:

        if skill in skill_learning_paths:

            recommendations[skill] = skill_learning_paths[skill]

    return recommendations


# ==========================================
# 4. GENERATE JOB ROLE RECOMMENDATIONS
# ==========================================

def generate_job_role_recommendations(resume_skills):

    recommendations = []

    for role, required_skills in job_roles.items():

        matching_skills = [
            skill for skill in required_skills
            if skill in resume_skills
        ]

        missing_skills = [
            skill for skill in required_skills
            if skill not in resume_skills
        ]

        if required_skills:

            match_percentage = round(
                len(matching_skills) / len(required_skills) * 100,
                2
            )

        else:

            match_percentage = 0

        recommendations.append({

            "role": role,

            "match_percentage": match_percentage,

            "matching_skills": matching_skills,

            "missing_skills": missing_skills

        })

    # Sort roles from highest to lowest matching score

    recommendations.sort(
        key=lambda item: item["match_percentage"],
        reverse=True
    )

    return recommendations


# ==========================================
# 5. TEST THE RECOMMENDATION ENGINE
# ==========================================

if __name__ == "__main__":

    sample_resume_skills = [
        "Python",
        "Machine Learning",
        "SQL",
        "Pandas",
        "NumPy",
        "TensorFlow",
        "Deep Learning"
    ]

    print("\n===== SKILLSYNC AI =====")

    print("\nJOB ROLE RECOMMENDATIONS")

    role_results = generate_job_role_recommendations(
        sample_resume_skills
    )

    for result in role_results:

        print("\nRecommended Role:", result["role"])

        print("Matching Score:", result["match_percentage"], "%")

        print("Matching Skills:", result["matching_skills"])

        print("Missing Skills:", result["missing_skills"])

        print("-" * 50)

    print("\nSKILL LEARNING RECOMMENDATIONS")

    sample_missing_skills = [
        "PyTorch",
        "Git",
        "GitHub"
    ]

    learning_results = generate_recommendations(
        sample_missing_skills
    )

    for skill, details in learning_results.items():

        print("\nSkill:", skill)

        print("Description:", details["description"])

        print("Learning Topics:")

        for topic in details["topics"]:
            print("-", topic)

        print("Project:", details["project"])
