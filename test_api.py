
import json
from types import SimpleNamespace
from fastapi.testclient import TestClient
import task2

client = TestClient(task2.app)


def test_success(monkeypatch):
    def mock_analyze(job_description, resume_text):
        return {
            "analysis": {
                "candidate_name": "John Smith",
                "score": 90,
                "matched_skills": ["Python", "FastAPI"],
                "missing_skills": [],
                "reasoning": "Good match"
            },
            "usage": {
                "prompt_tokens": 100,
                "response_tokens": 50
            }
        }

    monkeypatch.setattr(task2, "analyze_resume", mock_analyze)

    response = client.post(
        "/analyze",
        data={
            "job_description": "Python developer",
            "resume_text": "John knows Python and FastAPI"
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_invalid_json_then_success(monkeypatch):
    responses = [
        SimpleNamespace(
            text="Invalid JSON",
            usage_metadata=SimpleNamespace(
                prompt_token_count=10,
                candidates_token_count=5
            )
        ),
        SimpleNamespace(
            text=json.dumps({
                "candidate_name": "John Smith",
                "score": 90,
                "matched_skills": ["Python"],
                "missing_skills": [],
                "reasoning": "Good match"
            }),
            usage_metadata=SimpleNamespace(
                prompt_token_count=10,
                candidates_token_count=5
            )
        )
    ]

    calls = {"count": 0}

    def mock_generate_content(**kwargs):
        calls["count"] += 1
        return responses.pop(0)

    monkeypatch.setattr(
        task2.client.models,
        "generate_content",
        mock_generate_content
    )

    response = client.post(
        "/analyze",
        data={
            "job_description": "Python developer",
            "resume_text": "John knows Python"
        }
    )

    assert response.status_code == 200
    assert calls["count"] == 2


def test_empty_file():
    response = client.post(
        "/analyze",
        data={"job_description": "Python developer"},
        files={
            "resume_file": ("empty.txt", b"", "text/plain")
        }
    )

    assert response.status_code == 400


def test_wrong_file_type():
    response = client.post(
        "/analyze",
        data={"job_description": "Python developer"},
        files={
            "resume_file": ("resume.pdf", b"sample content", "application/pdf")
        }
    )

    assert response.status_code == 415
