import requests


def parse_repo_url(repo_url):
    parts = repo_url.rstrip("/").split("/")

    owner = parts[-2]
    repo = parts[-1]

    return owner, repo


def fetch_issue(repo_url, issue_number):
    owner, repo = parse_repo_url(repo_url)

    api_url = f"https://api.github.com/repos/{owner}/{repo}/issues/{issue_number}"

    response = requests.get(api_url)
    response.raise_for_status()

    data = response.json()

    return {
        "title": data.get("title", ""),
        "body": data.get("body", ""),
        "labels": [label["name"] for label in data.get("labels", [])],
        "url": data.get("html_url", ""),
        "comments_url": data.get("comments_url", ""),
    }


def fetch_issue_comments(repo_url, issue_number):
    owner, repo = parse_repo_url(repo_url)

    api_url = f"https://api.github.com/repos/{owner}/{repo}/issues/{issue_number}/comments"

    response = requests.get(api_url)
    response.raise_for_status()

    comments_data = response.json()

    comments = []

    for comment in comments_data:
        comments.append({
            "user": comment.get("user", {}).get("login", ""),
            "body": comment.get("body", ""),
            "url": comment.get("html_url", ""),
        })

    return comments


def fetch_issue_with_comments(repo_url, issue_number):
    """
    Fetch both issue details and comments in one call.
    Returns a dictionary with 'issue' and 'comments' keys.
    """
    issue = fetch_issue(repo_url, issue_number)
    comments = fetch_issue_comments(repo_url, issue_number)

    return {
        "issue": issue,
        "comments": comments,
    }