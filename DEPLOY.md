# Rack It Up — deployment checklist

1. Extract this clean source ZIP. Do not upload an existing .env, study.sqlite3, backups, or .venv. Rotate any API key that has previously been shared. The source contains no live key.
2. Create a repository at https://github.com/new (e.g. exampilot-ai). Upload the contents of this folder, including notes-assets and the Dockerfile/render.yaml. Use Git if the web uploader omits hidden files.
3. Go to https://dashboard.render.com/ → New → Blueprint. Connect the GitHub repository and review the plan and charges. The included blueprint creates a Docker web service and a PostgreSQL database. Availability of free plans depends on the account; do not approve paid resources without checking.
4. Enter the new GEMINI_API_KEY privately in Render when prompted. Set GEMINI_MODEL to gemini-flash-lite-latest if available on the key. Do not put secrets in GitHub or a PPT. COOKIE_SECURE is enabled for HTTPS in the blueprint.
5. Open the actual public HTTPS URL assigned by Render. Check /api/health and /api/status; the latter should show PostgreSQL and OCR true. Test AI, then upload a sample, generate notes, quiz, exam answer, and test login/progress. The included live_api_test.py can also test a local running server. Free hosting can have cold starts.
6. Paste the real live URL, repository URL, and video URL into slides 4 and 7. Confirm exact team details on Unstop. Record a 3-minute maximum video using the script. Upload deck and required links before the event deadline. Keep the service live through Demo Day (20 December).

Local test results are in TEST_RESULTS.txt. Gemini was simulated in these tests. Live cloud DB, deployment and actual Gemini accuracy are not verified. Existing local database is not migrated automatically.
