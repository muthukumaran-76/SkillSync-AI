
from sklearn.feature_extraction.text import TfidfVectorizer

documents = [
    "Python machine learning data science",
    "Python developer Flask SQL database",
    "Machine learning artificial intelligence Python"
]

# Create TF-IDF vectorizer
vectorizer = TfidfVectorizer()

# Convert text into numerical values
tfidf_matrix = vectorizer.fit_transform(documents)

print("Words learned by TF-IDF:")
print(vectorizer.get_feature_names_out())

print("\nTF-IDF Matrix:")
print(tfidf_matrix.toarray())
