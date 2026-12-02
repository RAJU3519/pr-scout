import json
from app.github_client import fetch_pull_request, post_comment
from app.review_graph import build_graph

def main():
    print("[PR Scout] Fetching PR...")
    pr = fetch_pull_request()
    context = json.dumps({
        "repository": pr["repo"], "number": pr["number"], "title": pr["title"],
        "description": pr["body"][:4000], "base": pr["base"], "head": pr["head"],
        "changed_files": pr["files"]
    }, ensure_ascii=False, indent=2)
    if not pr["files"]:
        result = "## PR Scout review\nNo reviewable text patches were returned."
    else:
        print(f"[PR Scout] Running review passes on {len(pr['files'])} file(s)...")
        result = build_graph().invoke({"context": context, "rules": pr["rules"]})["final"]
    print("[PR Scout] Posting comment...")
    post_comment(result)
    print("[PR Scout] Done.")

if __name__ == "__main__":
    main()
