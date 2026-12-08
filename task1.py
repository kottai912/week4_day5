
import os
import json
from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env file")

client = genai.Client(api_key=API_KEY)

app = FastAPI(
    title="AI Resume Analyzer API",
    description="Analyze resumes against job descriptions",
    version="1.0.0"
)

MODEL = "gemini-3.5-flash-lite"
MAX_FILE_SIZE = 2 * 1024 * 1024

INPUT_COST_PER_MILLION = 0.10
OUTPUT_COST_PER_MILLION = 0.40


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "message": "Resume Analyzer API is running"
    }


@app.post("/analyze")
async def analyze_resume(
    job_description: str = Form(...),
    resume_text: str = Form(None),
    resume_file: UploadFile = File(None)
):
    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty"
        )

    if resume_file is None and not resume_text:
        raise HTTPException(
            status_code=400,
            detail="Upload a resume file or provide resume text"
        )

    if resume_file is not None:
        if not resume_file.filename.lower().endswith(".txt"):
            raise HTTPException(
                status_code=415,
                detail="Only TXT resume files are supported"
            )

        content = await resume_file.read()

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Resume file exceeds the 2 MB size limit"
            )

        try:
            resume_text = content.decode("utf-8")
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="Resume file must use UTF-8 encoding"
            )

    if not resume_text or not resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Resume content cannot be empty"
        )

    prompt = f"""
    You are a professional resume analyzer.

    Compare the resume with the job description.

    Return only valid JSON with these fields:
    candidate_name: string
    score: integer between 0 and 100
    matched_skills: list of strings
    missing_skills: list of strings
    reasoning: short explanation

    Do not invent candidate details or skills.

    Resume:
    {resume_text}

    Job Description:
    {job_description}
    """

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config={
                "temperature": 0,
                "response_mime_type": "application/json"
            }
        )

        result = json.loads(response.text)

        score = int(result["score"])

        if score < 0 or score > 100:
            raise ValueError("Invalid score")

        usage = response.usage_metadata

        input_tokens = (
            usage.prompt_token_count if usage else 0
        )

        output_tokens = (
            usage.candidates_token_count if usage else 0
        )

        estimated_cost = (
            input_tokens * INPUT_COST_PER_MILLION / 1_000_000
            + output_tokens * OUTPUT_COST_PER_MILLION / 1_000_000
        )

        return {
            "candidate_name": result["candidate_name"],
            "score": score,
            "matched_skills": result["matched_skills"],
            "missing_skills": result["missing_skills"],
            "reasoning": result["reasoning"],
            "token_usage": {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": input_tokens + output_tokens
            },
            "estimated_cost_usd": round(estimated_cost, 8)
        }

    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="The AI returned an invalid response"
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="AI service is temporarily unavailable"
        )
