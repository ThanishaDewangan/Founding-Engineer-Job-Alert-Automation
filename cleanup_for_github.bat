@echo off
echo ============================================================
echo     Cleaning Up for GitHub Submission
echo ============================================================
echo.

echo Removing internal review files...
echo.

REM Remove internal review files
if exist REVIEW_FEEDBACK.md (
    del REVIEW_FEEDBACK.md
    echo [REMOVED] REVIEW_FEEDBACK.md
) else (
    echo [SKIP] REVIEW_FEEDBACK.md not found
)

if exist FINAL_SUMMARY.md (
    del FINAL_SUMMARY.md
    echo [REMOVED] FINAL_SUMMARY.md
) else (
    echo [SKIP] FINAL_SUMMARY.md not found
)

if exist STATUS.md (
    del STATUS.md
    echo [REMOVED] STATUS.md
) else (
    echo [SKIP] STATUS.md not found
)

if exist QUICK_FIXES.md (
    del QUICK_FIXES.md
    echo [REMOVED] QUICK_FIXES.md
) else (
    echo [SKIP] QUICK_FIXES.md not found
)

if exist SUBMISSION_READY.md (
    del SUBMISSION_READY.md
    echo [REMOVED] SUBMISSION_READY.md
) else (
    echo [SKIP] SUBMISSION_READY.md not found
)

if exist fix_paths.py (
    del fix_paths.py
    echo [REMOVED] fix_paths.py
) else (
    echo [SKIP] fix_paths.py not found
)

if exist GITHUB_CLEANUP_GUIDE.md (
    del GITHUB_CLEANUP_GUIDE.md
    echo [REMOVED] GITHUB_CLEANUP_GUIDE.md (this file)
) else (
    echo [SKIP] GITHUB_CLEANUP_GUIDE.md not found
)

echo.
echo ============================================================
echo     Cleanup Complete!
echo ============================================================
echo.
echo Files removed:
echo   - REVIEW_FEEDBACK.md (internal code review)
echo   - FINAL_SUMMARY.md (internal summary)
echo   - STATUS.md (internal status)
echo   - QUICK_FIXES.md (fix instructions)
echo   - SUBMISSION_READY.md (submission checklist)
echo   - fix_paths.py (already executed)
echo   - GITHUB_CLEANUP_GUIDE.md (this guide)
echo.
echo ============================================================
echo     IMPORTANT: Manual Checks Required
echo ============================================================
echo.
echo 1. Open config.json and verify it has PLACEHOLDER values
echo    (No real API keys should be present)
echo.
echo 2. Check .gitignore includes:
echo    - config.json (if it has real keys)
echo    - .env
echo    - *.db
echo    - *.log
echo    - __pycache__/
echo    - venv/
echo.
echo 3. Optional: Rename GOOGLE_DOC_SUBMISSION.md to
echo    PROCESS_DOCUMENTATION.md for GitHub
echo.
echo ============================================================
echo     Ready for GitHub!
echo ============================================================
echo.
echo Your repo is now clean and professional.
echo You can safely push to GitHub.
echo.
pause
