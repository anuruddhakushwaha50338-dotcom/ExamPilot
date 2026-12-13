# ExamPilot AI — Rack It Up 2026

Student Life & Learning prototype. Study notes, practice quizzes, doubt solver, study planner, exam practice, PYQ analysis and progress tracking.

See DEPLOY.md for cloud setup and TEST_RESULTS.txt for local tests.

## Local setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp -n .env.example .env
# Edit .env privately; configure GEMINI_API_KEY and optionally GEMINI_MODEL
python -m uvicorn app:app --port 8000
```
Open http://127.0.0.1:8000. For scanned PDF/image OCR, install Tesseract with English and Hindi language packs. Docker includes these packs.

## Tests
Run `python live_api_test.py` with the local server running and a valid API key. `test_local.py` uses simulated AI and a temporary SQLite database; install httpx and Pillow for the test harness.

AI-generated material may contain errors. Practice questions are not exam predictions. PYQ matching is a heuristic, not a guarantee of future questions.
