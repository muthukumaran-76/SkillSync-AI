import re

# Sample resume text
resume_text = """
I am a Computer Science student.
I have experience in Python,
Machine Learning and SQL.
I developed AI applications.
"""

# Step 1: Convert text to lowercase
text = resume_text.lower()

# Step 2: Remove special characters
text = re.sub(r'[^a-z0-9\s]', '', text)

# Step 3: Tokenization
words = text.split()

# Step 4: Remove common stop words
stop_words = {"i", "am", "a", "in", "and", "have"}

filtered_words = [
    word for word in words
    if word not in stop_words
]

print("Original Resume:")
print(resume_text)

print("\nProcessed Resume:")
print(filtered_words)
sentence = "I love Artificial Intelligence"

tokens = sentence.split()

print("\nTokenized Sentence:")
print(tokens)

print("\nNumber of Tokens:")
print(len(tokens))