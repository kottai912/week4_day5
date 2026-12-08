
import os
import json
import uuid
import time
import logging
import asyncio
from dotenv import load_dotenv
from fastapi import FastAPI, Form, File, UploadFile, HTTPException
from google import genai
from google.genai import types

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing in .env file")

client = genai.Client(api_key=API_KEY)

app = FastAPI()

MODEL = "gemini-3.5-flash-lite"
MAX_FILE_SIZE = 2 * 1024 * 1024
MAX_RESUME_CHARS = 100000
TIMEOUT_SECONDS = 30
MAX_RETRIES = 3


def analyze_resume(job_description, resume_text):
    prompt = f"""
Analyze the resume against the job description.

Return only valid JSON with these fields:
candidate_name, score, matched_skills, missing_skills, reasoning.

Job Description:
{job_description}

Resume:
{resume_text}
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json"
        )
    )

    result = json.loads(response.text)

    return {
        "analysis": result,
        "usage": {
            "prompt_tokens": getattr(response.usage_metadata, "prompt_token_count", 0),
            "response_tokens": getattr(response.usage_metadata, "candidates_token_count", 0)
        }
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/analyze")
async def analyze(
    job_description: str = Form(...),
    resume_text: str = Form(None),
    resume_file: UploadFile = File(None)
):
    request_id = str(uuid.uuid4())
    logger.info("Request started: %s", request_id)

    try:
        if not job_description.strip():
            raise HTTPException(
                status_code=400,
                detail="Job description cannot be empty"
            )

        if resume_file:
            if not resume_file.filename.lower().endswith(".txt"):
                raise HTTPException(
                    status_code=415,
                    detail="Only TXT files are supported"
                )

            content = await resume_file.read()

            if len(content) > MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=413,
                    detail="Resume file exceeds the 2 MB limit"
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
                detail="Please provide resume text or upload a TXT file"
            )

        if len(resume_text) > MAX_RESUME_CHARS:
            raise HTTPException(
                status_code=413,
                detail="Resume is too long. Please upload a shorter resume"
            )

        last_error = None

        for attempt in range(MAX_RETRIES):
            try:
                result = await asyncio.wait_for(
                    asyncio.to_thread(
                        analyze_resume,
                        job_description,
                        resume_text
                    ),
                    timeout=TIMEOUT_SECONDS
                )

                logger.info("Request successful: %s", request_id)

                return {
                    "request_id": request_id,
                    "status": "success",
                    **result
                }

            except asyncio.TimeoutError as error:
                last_error = error
                logger.warning(
                    "Request timeout. Attempt %s: %s",
                    attempt + 1,
                    request_id
                )

            except json.JSONDecodeError as error:
                last_error = error
                logger.warning(
                    "Invalid JSON. Attempt %s: %s",
                    attempt + 1,
                    request_id
                )

            except Exception as error:
                last_error = error
                error_text = str(error).lower()

                if not any(word in error_text for word in [
                    "429", "500", "503", "timeout",
                    "resource_exhausted", "unavailable"
                ]):
                    logger.exception("LLM request failed: %s", request_id)
                    raise HTTPException(
                        status_code=502,
                        detail="Unable to analyze resume. Please try again later"
                    )

                logger.warning(
                    "Temporary LLM error. Attempt %s: %s",
                    attempt + 1,
                    request_id
                )

            if attempt < MAX_RETRIES - 1:
                await asyncio.sleep(2 ** attempt)

        if isinstance(last_error, asyncio.TimeoutError):
            raise HTTPException(
                status_code=503,
                detail="AI service timed out. Please try again later"
            )

        if isinstance(last_error, json.JSONDecodeError):
            raise HTTPException(
                status_code=502,
                detail="AI service returned invalid data. Please try again"
            )

        raise HTTPException(
            status_code=503,
            detail="AI service is temporarily unavailable. Please try again later"
        )

    except HTTPException as error:
        logger.warning(
            "Request failed: %s - %s",
            request_id,
            error.detail
        )
        raise error

    except Exception:
        logger.exception("Unexpected error: %s", request_id)
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred"
        )
