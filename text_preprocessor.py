
import re
from nltk.stem import WordNetLemmatizer
from resume_parser import extract_resume_text


# 1. Text cleaning
def clean_text(text):

    text = text.lower()

    text = re.sub(r'[^a-zA-Z\s]', '', text)

    text = re.sub(r'\s+', ' ', text).strip()

    return text


# 2. Tokenization
def tokenize_text(text):

    tokens = text.split()

    return tokens


# 3. Stopword removal
def remove_stopwords(tokens):

    stopwords = {
        "i", "have", "in", "and", "the",
        "is", "are", "a", "an", "of", "to",
        "be", "we", "with", "for", "on",
        "this", "that", "it", "was", "were"
    }

    filtered_tokens = [
        word for word in tokens
        if word not in stopwords
    ]

    return filtered_tokens


# 4. Lemmatization
def lemmatize_words(tokens):

    lemmatizer = WordNetLemmatizer()

    lemmatized_tokens = [
        lemmatizer.lemmatize(word, pos="v")
        for word in tokens
    ]

    return lemmatized_tokens


# 5. Complete text preprocessing
def preprocess_text(text):

    cleaned_text = clean_text(text)

    tokens = tokenize_text(cleaned_text)

    filtered_tokens = remove_stopwords(tokens)

    lemmatized_tokens = lemmatize_words(filtered_tokens)

    return " ".join(lemmatized_tokens)


# 6. Test the complete module
if __name__ == "__main__":

    sample_text = (
        "I have been developing Python applications "
        "and studying Machine Learning!"
    )

    processed_text = preprocess_text(sample_text)

    print("Original Text:", sample_text)

    print("\nPreprocessed Text:", processed_text)

    # Test actual resume
    resume_text = extract_resume_text("sample_resume.docx")

    if resume_text:

        processed_resume = preprocess_text(resume_text)

        print("\nPreprocessed Resume:")
        print(processed_resume)

    # Test job description
    try:
        with open("sample_job.txt", "r", encoding="utf-8") as file:

            job_text = file.read()

        processed_job = preprocess_text(job_text)

        print("\nPreprocessed Job Description:")
        print(processed_job)

    except Exception as error:

        print("Error processing job description:", error)
