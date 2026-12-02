import os
from github import Github
from github.GithubException import GithubException

def required(name):
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing environment variable: {name}")
    return value

def fetch_pull_request():
    repo = Github(required("GITHUB_TOKEN")).get_repo(required("GITHUB_REPOSITORY"))
    pr = repo.get_pull(int(required("PR_NUMBER")))
    files, used = [], 0
    for f in pr.get_files():
        if len(files) >= int(os.getenv("MAX_FILES", "30")) or used >= int(os.getenv("MAX_PATCH_CHARS", "50000")):
            break
        patch = (f.patch or "[No text patch available]")[:int(os.getenv("MAX_PATCH_CHARS", "50000")) - used]
        used += len(patch)
        files.append({"filename": f.filename, "status": f.status, "patch": patch})
    rules = ""
    try:
        item = repo.get_contents(".agent-review.md", ref=pr.base.sha)
        rules = item.decoded_content.decode("utf-8")
    except GithubException:
        pass
    return {"repo": repo.full_name, "number": pr.number, "title": pr.title,
            "body": pr.body or "", "base": pr.base.ref, "head": pr.head.ref,
            "files": files, "rules": rules}

def post_comment(body):
    repo = Github(required("GITHUB_TOKEN")).get_repo(required("GITHUB_REPOSITORY"))
    repo.get_pull(int(required("PR_NUMBER"))).create_issue_comment(body)
