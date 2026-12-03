from nltk.stem import WordNetLemmatizer

sentence = "Students are running and studying different technologies"

# Tokenization
words = sentence.lower().split()

# Stop words
stop_words = {"are", "and"}

# Remove stop words
filtered_words = [
    word for word in words
    if word not in stop_words
]

# Lemmatization
lemmatizer = WordNetLemmatizer()

final_words = [
    lemmatizer.lemmatize(word)
    for word in filtered_words
]

print("Original words:", words)
print("After stop-word removal:", filtered_words)
print("After lemmatization:", final_words)