# Security

Never commit credentials, .env files, private narration, client media or personal information. A public repository exposes all committed branches and history.

Use your own Google account and a free-tier project with billing disabled. If you later configure Gemini API automation, store the key in GitHub Actions Secrets (GEMINI_API_KEY) or a local environment variable. Never supply secrets to a workflow that executes unreviewed AI-generated code or code from a pull request. Separate trusted voice generation from rendering. Never use pull_request_target to run contributor code.

The initial smoke workflow uses read-only repository permissions, no API keys and a finite timeout. Review dependency and action updates. For production, pin action commit SHAs and lock dependency versions.

If a key leaks, revoke it immediately; deleting a file is not sufficient to remove it from Git history. Report vulnerabilities privately to the maintainer; do not post credentials in an issue.
