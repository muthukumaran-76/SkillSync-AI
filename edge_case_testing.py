# SkillSync AI - Edge Case Testing

import tempfile
import os

from docx import Document

from combined_matcher import (
    analyze_resume,
    calculate_skill_match
)


# TEST 1: Empty Resume

print("\n========== TEST 1: EMPTY RESUME ==========")

with tempfile.NamedTemporaryFile(
    suffix=".docx",
    delete=False
) as temp_file:
    empty_resume_path = temp_file.name

document = Document()
document.save(empty_resume_path)

try:
    result = analyze_resume(
        empty_resume_path,
        "Looking for a Python developer with SQL skills."
    )

    print("Result:", result)

finally:
    os.remove(empty_resume_path)


# TEST 2: Empty Job Description

print("\n========== TEST 2: EMPTY JOB DESCRIPTION ==========")

result = analyze_resume(
    "sample_resume_2.docx",
    ""
)

print("Result:", result)


# TEST 3: Unrelated Resume

print("\n========== TEST 3: UNRELATED RESUME ==========")

resume = """
Graphic designer experienced in Photoshop,
Illustrator, Figma, Canva and logo design.
"""

job = """
Python developer required with Python,
Django, Flask, SQL and REST API skills.
"""

matching, missing, score = calculate_skill_match(
    resume, job
)

print("Matching Skills:", matching)
print("Missing Skills:", missing)
print("Skill Coverage:", score, "%")


# TEST 4: Only One Matching Skill

print("\n========== TEST 4: PARTIAL SKILL MATCH ==========")

resume = """
I have knowledge of Python programming.
"""

job = """
Required skills: Python, Django, Flask, SQL and REST API.
"""

matching, missing, score = calculate_skill_match(
    resume, job
)

print("Matching Skills:", matching)
print("Missing Skills:", missing)
print("Skill Coverage:", score, "%")


# TEST 5: All Required Skills Present

print("\n========== TEST 5: COMPLETE SKILL MATCH ==========")

resume = """
Python developer with Python, Django,
Flask, SQL and REST API knowledge.
"""

job = """
Required skills: Python, Django, Flask, SQL and REST API.
"""

matching, missing, score = calculate_skill_match(
    resume, job
)

print("Matching Skills:", matching)
print("Missing Skills:", missing)
print("Skill Coverage:", score, "%")


print("\n========== EDGE CASE TESTING COMPLETED ==========")