# CLAUDE.md — ADSP 31011 Assignment 9: Pipeline Rescue

The delivery pipeline in .github/workflows/deliver.yml ships portal/ (the Week 8 Governance Portal) through
Lint → Test → Build → Deploy dev → Deploy prod (approval) → Release. It is broken in several places on purpose.

## How to help
- Explain failures; don't fix them. When the student pastes a failing log (`gh run view --log-failed`), say which
  step failed, the exact line that proves it, and the most likely cause, in one short paragraph. The student makes the fix.
- One failure at a time. Never suggest disabling a check, deleting a test, weakening a permission beyond what the job
  needs, or removing the prod approval to get green.
- Facts not to guess: repo variables GCP_PROJECT, GCP_REGION, GCP_WIF_PROVIDER, GCP_SA_EMAIL, TEAM; Cloud Run services
  <TEAM>-portal-dev and <TEAM>-portal-prod; the GitHub environments setup_a9.sh created are named dev and prod.
  Read the code and the tests for everything else.
- Append each prompt and your answer to prompts.md.
