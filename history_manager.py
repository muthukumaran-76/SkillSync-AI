# SkillSync AI - SQLite Analysis History Manager

import sqlite3

DATABASE_NAME = "skillsync_history.db"


# 1. Initialize database
def initialize_database():

    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analysis_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resume_filename TEXT NOT NULL,
            job_description TEXT NOT NULL,
            tfidf_score REAL,
            semantic_score REAL,
            skill_score REAL,
            combined_score REAL,
            matching_skills TEXT,
            missing_skills TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


# 2. Save analysis results
def save_analysis(
    resume_filename,
    job_description,
    tfidf_score,
    semantic_score,
    skill_score,
    combined_score,
    matching_skills,
    missing_skills
):

    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO analysis_history (
            resume_filename,
            job_description,
            tfidf_score,
            semantic_score,
            skill_score,
            combined_score,
            matching_skills,
            missing_skills
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        resume_filename,
        job_description,
        tfidf_score,
        semantic_score,
        skill_score,
        combined_score,
        ", ".join(matching_skills),
        ", ".join(missing_skills)
    ))

    connection.commit()
    connection.close()

    print("Analysis saved successfully!")


# 3. Retrieve all analysis records
def get_all_analyses():

    connection = sqlite3.connect(DATABASE_NAME)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM analysis_history
        ORDER BY created_at DESC, id DESC
    """)

    records = cursor.fetchall()

    connection.close()

    return records


# 4. Test retrieving history
if __name__ == "__main__":

    initialize_database()

    history = get_all_analyses()

    print("\n===== SKILLSYNC AI - ANALYSIS HISTORY =====")

    if history:

        for record in history:

            print("\nAnalysis ID:", record[0])
            print("Resume:", record[1])
            print("Job Description:", record[2])
            print("TF-IDF Score:", record[3])
            print("Semantic Score:", record[4])
            print("Skill Coverage:", record[5])
            print("Combined Score:", record[6])
            print("Matching Skills:", record[7])
            print("Missing Skills:", record[8])
            print("Created At:", record[9])

    else:

        print("No analysis history found.")