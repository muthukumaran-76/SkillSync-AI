
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

resume = """
I know Python, Machine Learning, SQL and Data Science.
I have developed AI projects.
"""

job_description = """
I know Python, Machine Learning, SQL and Data Science.
I have developed AI projects.
"""

documents = [resume, job_description]

# Convert text into TF-IDF vectors
vectorizer = TfidfVectorizer()
tfidf_matrix = vectorizer.fit_transform(documents)

# Calculate cosine similarity
similarity = cosine_similarity(
    tfidf_matrix[0:1],
    tfidf_matrix[1:2]
)

score = similarity[0][0] * 100

print("Resume and Job Description Similarity:")
print(f"{score:.2f}%")
