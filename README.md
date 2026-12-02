# PR Scout — runnable starter

This starter implements the PR Scout design: GitHub Actions triggers a Docker container; PyGithub fetches the pull request diff; `.agent-review.md` supplies repository rules; LangGraph runs correctness, security and maintainability passes; Ollama provides primary/fallback LLM inference; PyGithub posts one consolidated PR comment.

**Important:** This is a new runnable starter based on your resume description and our prior design discussions, not recovered original source code. It reviews diffs as text. It does not execute PR code. Docker packages/runs the reviewer application; it is not, by itself, a sandbox for arbitrary untrusted code.

## Requirements
- Python 3.11+
- Docker
- GitHub repository and a token with repository contents read + PR/issues write permissions
- Ollama endpoint reachable from the machine/container

## Fast local run
1. Install Ollama, then pull models:
   ```bash
   ollama pull qwen2.5:3b
   ollama pull qwen2.5:1.5b
   ollama serve
   ```
2. Install Python dependencies:
   ```powershell
   python -m venv .venv
   .venv\\Scripts\\Activate.ps1
   pip install -r requirements.txt
   ```
3. Set variables (PowerShell):
   ```powershell
   $env:GITHUB_TOKEN="YOUR_TOKEN"
   $env:GITHUB_REPOSITORY="OWNER/REPO"
   $env:PR_NUMBER="1"
   $env:OLLAMA_BASE_URL="http://localhost:11434"
   python -m app.main
   ```

## Docker run
```bash
docker build -t pr-scout .
```
PowerShell:
```powershell
docker run --rm -e GITHUB_TOKEN="$env:GITHUB_TOKEN" -e GITHUB_REPOSITORY="OWNER/REPO" -e PR_NUMBER="1" -e OLLAMA_BASE_URL="http://host.docker.internal:11434" pr-scout
```
On Linux, configure a host-gateway or reachable Ollama address instead of assuming `host.docker.internal` works.

## GitHub Actions
Copy `.github/workflows/pr-scout.yml` into your repository. Add a secret named `OLLAMA_BASE_URL` that points to an inference endpoint reachable by the GitHub-hosted runner. A GitHub-hosted runner cannot reach Ollama running only on your laptop. Do not expose an unauthenticated Ollama endpoint publicly. Fork PRs may have restricted write permissions for `GITHUB_TOKEN`.

## Configuration
`GITHUB_TOKEN`, `GITHUB_REPOSITORY`, `PR_NUMBER` are required.
Optional: `OLLAMA_BASE_URL` (default `http://localhost:11434`), `PRIMARY_MODEL` (`qwen2.5:3b`), `FALLBACK_MODEL` (`qwen2.5:1.5b`), `MAX_FILES` (30), `MAX_PATCH_CHARS` (50000), `REQUEST_TIMEOUT` (90 seconds).

## Flow
PR event → GitHub Actions → Docker build/run → PyGithub fetches PR/diff → load `.agent-review.md` from base branch → LangGraph review passes → consolidate → PyGithub posts comment.

## Security notes
Use least-privilege credentials. Do not run code from PRs in this reviewer. The agent treats diff text as untrusted prompt input, but this is not a complete prompt-injection defence. Human review remains required.

Testing PR Scout review functionality.
