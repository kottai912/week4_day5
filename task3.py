
import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = "gemini-3.5-flash-lite"

golden_dataset = [
    {"resume": "John has Python, FastAPI and SQL skills.", "expected": ["Python", "FastAPI", "SQL"]},
    {"resume": "Sarah knows Java, Spring Boot and MySQL.", "expected": ["Java", "Spring Boot", "MySQL"]},
    {"resume": "David works with Machine Learning, Python and TensorFlow.", "expected": ["Machine Learning", "Python", "TensorFlow"]},
    {"resume": "Mary has HTML, CSS and JavaScript skills.", "expected": ["HTML", "CSS", "JavaScript"]},
    {"resume": "Alex knows React, Node.js and MongoDB.", "expected": ["React", "Node.js", "MongoDB"]},
    {"resume": "Priya works with AWS, Docker and Kubernetes.", "expected": ["AWS", "Docker", "Kubernetes"]},
    {"resume": "Robert has Excel, Power BI and SQL skills.", "expected": ["Excel", "Power BI", "SQL"]},
    {"resume": "Lisa knows Python, Pandas and NumPy.", "expected": ["Python", "Pandas", "NumPy"]}
]

old_prompt = """
Extract skills from this resume.
Return JSON with a skills list.

Resume:
{resume}
"""

improved_prompt = """
You are an expert resume skill extraction system.

Read the entire resume carefully.
Extract every explicitly mentioned technical skill.
Include programming languages, frameworks, databases,
cloud platforms, tools and software.
Do not invent skills.
Do not omit skills that are clearly mentioned.
Avoid duplicate skills.
Preserve the original skill names.

Return only valid JSON in this format:
{"skills": ["Python", "FastAPI", "SQL"]}

Resume:
{resume}
"""



def extract_skills(resume, prompt):
    response = client.models.generate_content(
        model=MODEL,
        contents=prompt.replace("{resume}", resume),
        config=types.GenerateContentConfig(
            response_mime_type="application/json"
        )
    )

    result = json.loads(response.text)

    if isinstance(result, list):
        return result

    if isinstance(result, dict):
        return result.get("skills", [])

    return []

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt.format(resume=resume),
        config=types.GenerateContentConfig(
            response_mime_type="application/json"
        )
    )

    result = json.loads(response.text)
    return result.get("skills", [])


def evaluate(prompt, title):
    true_positive = 0
    false_positive = 0
    false_negative = 0
    exact_matches = 0

    for item in golden_dataset:
        expected = {skill.lower() for skill in item["expected"]}

        predicted_list = extract_skills(item["resume"], prompt)
        predicted = {skill.lower() for skill in predicted_list}

        true_positive += len(expected & predicted)
        false_positive += len(predicted - expected)
        false_negative += len(expected - predicted)

        if expected == predicted:
            exact_matches += 1

    precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else 0
    recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else 0
    accuracy = exact_matches / len(golden_dataset)

    print("\n", title)
    print("Precision:", round(precision, 2))
    print("Recall:", round(recall, 2))
    print("Extraction Accuracy:", round(accuracy, 2))

    return precision, recall, accuracy


print("BEFORE PROMPT IMPROVEMENT")
before = evaluate(old_prompt, "Old Prompt Results")

print("\nAFTER PROMPT IMPROVEMENT")
after = evaluate(improved_prompt, "Improved Prompt Results")

print("\nIMPROVEMENT")
print("Precision Change:", round(after[0] - before[0], 2))
print("Recall Change:", round(after[1] - before[1], 2))
print("Accuracy Change:", round(after[2] - before[2], 2))
