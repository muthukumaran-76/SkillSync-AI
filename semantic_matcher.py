from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
# Load the pre-trained Sentence Transformer model
model = SentenceTransformer("all-MiniLM-L6-v2")

print("Sentence Transformer model loaded successfully!")
# Sample resume text
resume_text = """
Python developer with experience in
Machine Learning, SQL and Django.
"""

# Convert resume text into an embedding
resume_embedding = model.encode(resume_text)

print("\nResume Embedding:")
print(resume_embedding)

print("\nEmbedding Dimensions:")
print(resume_embedding.shape)
# Sample job description
job_description = """
Looking for a candidate who can develop
predictive AI systems using Python and
machine learning techniques.
"""

# Convert job description into an embedding
job_embedding = model.encode(job_description)

print("\nJob Description Embedding:")
print(job_embedding)

print("\nJob Embedding Dimensions:")
print(job_embedding.shape)
# Calculate semantic similarity
similarity = cosine_similarity(
    [resume_embedding],
    [job_embedding]
)[0][0]

# Convert similarity into percentage
matching_percentage = round(similarity * 100, 2)

print("\nSemantic Matching Percentage:", matching_percentage, "%")