# AI Resume Analyzer

## 1. Purpose

AI Resume Analyzer is an AI-powered application that analyzes resumes against job descriptions.

It extracts candidate skills, identifies matching and missing skills, provides a matching score, and explains the results.

## 2. Architecture

The application uses:

- Python – Programming language
- FastAPI – Backend API framework
- Google Gemini – AI-powered resume analysis
- Uvicorn – API server
- Pytest – Automated testing
- Pytest-cov – Code coverage

### Application Flow

1. User uploads a resume or enters resume text.
2. User provides a job description.
3. FastAPI receives the request.
4. Gemini analyzes the resume.
5. The API returns structured JSON results.

## 3. Project Structure

```text
week4_day5/
│
├── task1.py
├── task2.py
├── task3.py
├── test_api.py
├── evaluate.py
├── README.md
├── .env
└── .env.example
```

## 4. Setup Instructions

Install Python and required packages.

```bash
py -m pip install fastapi uvicorn python-multipart python-dotenv google-genai pytest httpx pytest-cov
```

## 5. Environment Variables

Create a `.env` file.

```text
GEMINI_API_KEY=your_gemini_api_key
```

Never upload your actual API key to GitHub.

Create `.env.example`:

```text
GEMINI_API_KEY=your_api_key_here
```

## 6. Run the Application

Start the API server:

```bash
py -m uvicorn task2:app --reload
```

Open the API documentation:

```text
http://127.0.0.1:8000/docs
```

## 7. Example API Request

```bash
curl -X POST "http://127.0.0.1:8000/analyze" -F "job_description=Python developer with FastAPI and SQL skills" -F "resume_text=John Smith knows Python, FastAPI and SQL"
```

## 8. Example Output

```json
{
  "status": "success",
  "analysis": {
    "candidate_name": "John Smith",
    "score": 90,
    "matched_skills": ["Python", "FastAPI", "SQL"],
    "missing_skills": [],
    "reasoning": "Good match"
  }
}
```

Example output only. Actual results depend on the AI response.

## 9. Testing

Run automated tests:

```bash
py -m pytest test_api.py -v
```

Check code coverage:

```bash
py -m pytest test_api.py --cov=task2 --cov-report=term-missing
```

Current test results:

- Tests passed: 4
- Tests failed: 0
- Code coverage: 71%

## 10. Evaluation

Golden dataset contains 8 resumes.

| Metric | Result |
|---|---:|
| Precision | 1.00 |
| Recall | 1.00 |
| Extraction Accuracy | 1.00 |

Prompt improvement comparison showed no change on this dataset.

## 11. Limitations

- AI-generated results may contain errors.
- Resume quality affects extraction accuracy.
- The application depends on the Gemini API.
- API availability and response time may vary.
- Evaluation uses a small dataset of 8 resumes.

## 12. Fairness Note

The system should evaluate candidates based on job-related skills and qualifications.

It should not make decisions based on personal characteristics such as gender, age, religion, or background.

Human review is recommended before making hiring decisions.

## 13. Conclusion

The AI Resume Analyzer demonstrates resume analysis using FastAPI and Google Gemini, with automated testing, evaluation, and error handling.