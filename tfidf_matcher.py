
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# 1. Calculate resume and job similarity
def calculate_similarity(resume_text, job_description):

    # Combine both documents
    documents = [resume_text, job_description]

    # Convert both documents into TF-IDF vectors
    vectorizer = TfidfVectorizer()

    vectors = vectorizer.fit_transform(documents)

    # Separate resume and job vectors
    resume_vector = vectors[0]
    job_vector = vectors[1]

    # Calculate cosine similarity
    similarity = cosine_similarity(
        resume_vector, job_vector
    )[0][0]

    # Convert into percentage
    matching_percentage = round(similarity * 100, 2)

    return matching_percentage


# 2. Test the matching engine
if __name__ == "__main__":

    resume_text = """
    Python developer with experience in
    Machine Learning, SQL and Django.
    """

    job_description = """
    Looking for a candidate who can develop
    predictive AI systems using Python and
    machine learning techniques.
    """
    score = calculate_similarity(
        resume_text, job_description
    )

    print("Resume Matching Percentage:", score, "%")
