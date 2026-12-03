
from skill_extractor import extract_skills
from resume_parser import extract_resume_text


# 1. Read job description
def extract_job_description(file_path):

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            job_text = file.read()

        if not job_text.strip():
            raise ValueError("Job description is empty!")

        return job_text

    except Exception as error:
        print("Error reading job description:", error)
        return None


# 2. Extract required skills from job description
def analyze_job_description(job_text):

    required_skills = extract_skills(job_text)

    return required_skills


# 3. Extract skills from resume
def analyze_resume(resume_path):

    resume_text = extract_resume_text(resume_path)

    if not resume_text:
        return None

    resume_skills = extract_skills(resume_text)

    return resume_skills


# 4. Compare resume skills with job requirements
def compare_skills(resume_skills, required_skills):

    matching_skills = [
        skill for skill in required_skills
        if skill in resume_skills
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill not in resume_skills
    ]

    return matching_skills, missing_skills


# 5. Calculate skill coverage
def calculate_skill_coverage(matching_skills, required_skills):

    if not required_skills:
        return 0

    coverage = (
        len(matching_skills) / len(required_skills)
    ) * 100

    return round(coverage, 2)


# 6. Main program
if __name__ == "__main__":

    job_file = "sample_job.txt"
    resume_file = "sample_resume_2.docx"

    # Read job description
    job_description = extract_job_description(job_file)

    if job_description:

        print("\nJob Description Extracted Successfully!")
        print(job_description)

        # Extract job skills
        required_skills = analyze_job_description(job_description)

        print("\nRequired Technical Skills:")
        for skill in required_skills:
            print("-", skill)

        print("\nTotal required skills:", len(required_skills))

        # Extract resume skills
        resume_skills = analyze_resume(resume_file)

        if resume_skills is not None:

            print("\nResume Skills:")
            for skill in resume_skills:
                print("-", skill)

            # Compare skills
            matching_skills, missing_skills = compare_skills(
                resume_skills,
                required_skills
            )

            print("\nMatching Skills:")
            for skill in matching_skills:
                print("-", skill)

            print("\nMissing Skills:")
            for skill in missing_skills:
                print("-", skill)

            # Calculate coverage
            coverage = calculate_skill_coverage(
                matching_skills,
                required_skills
            )

            print("\nSkill Coverage:", coverage, "%")

        else:
            print("\nResume could not be processed.")
