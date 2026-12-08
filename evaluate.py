
golden_dataset = [
    {
        "resume": "John has Python, FastAPI and SQL skills.",
        "expected_skills": ["Python", "FastAPI", "SQL"]
    },
    {
        "resume": "Sarah knows Java, Spring Boot and MySQL.",
        "expected_skills": ["Java", "Spring Boot", "MySQL"]
    },
    {
        "resume": "David works with Machine Learning, Python and TensorFlow.",
        "expected_skills": ["Machine Learning", "Python", "TensorFlow"]
    },
    {
        "resume": "Mary has HTML, CSS and JavaScript skills.",
        "expected_skills": ["HTML", "CSS", "JavaScript"]
    },
    {
        "resume": "Alex knows React, Node.js and MongoDB.",
        "expected_skills": ["React", "Node.js", "MongoDB"]
    },
    {
        "resume": "Priya works with AWS, Docker and Kubernetes.",
        "expected_skills": ["AWS", "Docker", "Kubernetes"]
    },
    {
        "resume": "Robert has Excel, Power BI and SQL skills.",
        "expected_skills": ["Excel", "Power BI", "SQL"]
    },
    {
        "resume": "Lisa knows Python, Pandas and NumPy.",
        "expected_skills": ["Python", "Pandas", "NumPy"]
    }
]


def extract_skills(resume):
    all_skills = [
        "Python", "FastAPI", "SQL", "Java", "Spring Boot",
        "MySQL", "Machine Learning", "TensorFlow", "HTML",
        "CSS", "JavaScript", "React", "Node.js", "MongoDB",
        "AWS", "Docker", "Kubernetes", "Excel", "Power BI",
        "Pandas", "NumPy"
    ]

    return [
        skill for skill in all_skills
        if skill.lower() in resume.lower()
    ]


total_true_positive = 0
total_false_positive = 0
total_false_negative = 0
correct_resumes = 0

for item in golden_dataset:
    expected = set(item["expected_skills"])
    predicted = set(extract_skills(item["resume"]))

    true_positive = len(expected & predicted)
    false_positive = len(predicted - expected)
    false_negative = len(expected - predicted)

    total_true_positive += true_positive
    total_false_positive += false_positive
    total_false_negative += false_negative

    if expected == predicted:
        correct_resumes += 1

precision = total_true_positive / (
    total_true_positive + total_false_positive
)

recall = total_true_positive / (
    total_true_positive + total_false_negative
)

accuracy = correct_resumes / len(golden_dataset)

print("Golden Dataset Size:", len(golden_dataset))
print("Skill Extraction Precision:", round(precision, 2))
print("Skill Extraction Recall:", round(recall, 2))
print("Extraction Accuracy:", round(accuracy, 2))
