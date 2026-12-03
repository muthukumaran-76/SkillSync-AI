from tfidf_matcher import calculate_similarity
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from skill_extractor import extract_skills
from resume_parser import extract_resume_text
# Load the pre-trained Sentence Transformer model
model = SentenceTransformer("all-MiniLM-L6-v2")

print("Combined Matching Engine Initialized!")
# Calculate semantic similarity
def calculate_semantic_similarity(resume_text, job_description):

    # Convert resume into embedding
    resume_embedding = model.encode(resume_text)

    # Convert job description into embedding
    job_embedding = model.encode(job_description)

    # Calculate cosine similarity
    similarity = cosine_similarity(
        [resume_embedding],
        [job_embedding]
    )[0][0]

    # Convert into percentage
    return round(similarity * 100, 2)
# Compare resume skills with job requirements
def calculate_skill_match(resume_text, job_description):

    # Extract skills from resume
    resume_skills = extract_skills(resume_text)

    # Extract required skills from job description
    required_skills = extract_skills(job_description)

    # Find matching skills
    matching_skills = [
        skill for skill in required_skills
        if skill in resume_skills
    ]

    # Find missing skills
    missing_skills = [
        skill for skill in required_skills
        if skill not in resume_skills
    ]

    # Calculate skill coverage
    if required_skills:
        skill_percentage = round(
            len(matching_skills) / len(required_skills) * 100, 2
        )
    else:
        skill_percentage = 0

    return matching_skills, missing_skills, skill_percentage
# Calculate TF-IDF matching score
def calculate_tfidf_match(resume_text, job_description):

    score = calculate_similarity(
        resume_text,
        job_description
    )

    return score
# Calculate weighted overall matching score
def calculate_combined_score(tfidf_score, semantic_score, skill_score):

    combined_score = (
        (tfidf_score * 0.20) +
        (semantic_score * 0.40) +
        (skill_score * 0.40)
    )

    return round(combined_score, 2)

# Analyse resume against job description
def analyze_resume(resume_path, job_description):
    # Validate job description
    if not job_description or not job_description.strip():
        print("Error: Job description cannot be empty!")
        return None

    # Extract resume text
    resume_text = extract_resume_text(resume_path)

    if not resume_text:
        print("Error: Please provide a valid PDF or DOCX resume.")
        return None
    # Calculate individual matching scores
    tfidf_score = calculate_tfidf_match(
        resume_text, job_description
    )

    semantic_score = calculate_semantic_similarity(
        resume_text, job_description
    )

    matching_skills, missing_skills, skill_score = calculate_skill_match(
        resume_text, job_description
    )

    # Calculate overall score
    combined_score = calculate_combined_score(
        tfidf_score, semantic_score, skill_score
    )

    # Return all results
    return {
        "tfidf_score": tfidf_score,
        "semantic_score": semantic_score,
        "skill_score": skill_score,
        "combined_score": combined_score,
        "matching_skills": matching_skills,
        "missing_skills": missing_skills
    }
# Main program
if __name__ == "__main__":

    resume_file = "sample_resume_2.docx"

    job_description = """
    Looking for a candidate who can develop
    predictive AI systems using Python and
    machine learning techniques.

    Experience with SQL and TensorFlow is preferred.
    """

    results = analyze_resume(
        resume_file,
        job_description
    )

    if results:

        print("\n===== SKILLSYNC AI - MATCHING RESULTS =====")

        print("\nTF-IDF Score:", results["tfidf_score"], "%")

        print("Semantic Score:", results["semantic_score"], "%")

        print("Skill Coverage:", results["skill_score"], "%")

        print("\nOverall Matching Score:",
              results["combined_score"], "%")

        print("\nMatching Skills:")
        for skill in results["matching_skills"]:
            print("-", skill)

        print("\nMissing Skills:")
        for skill in results["missing_skills"]:
            print("-", skill)