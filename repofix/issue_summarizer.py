def summarize_issue(issue, comments):
    summary_parts = []

    summary_parts.append(f"Title: {issue['title']}")
    summary_parts.append(f"Body: {issue['body']}")

    if issue["labels"]:
        summary_parts.append(f"Labels: {', '.join(issue['labels'])}")
    else:
        summary_parts.append("Labels: None")

    if comments:
        summary_parts.append("Comments:")
        for comment in comments:
            summary_parts.append(f"- {comment['user']}: {comment['body']}")
    else:
        summary_parts.append("Comments: None")

    return "\n\n".join(summary_parts)