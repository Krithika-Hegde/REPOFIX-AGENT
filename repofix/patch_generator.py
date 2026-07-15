def generate_patch_preview(issue_summary, repair_plan, relevant_files):
    patch_lines = []

    patch_lines.append("Patch Preview")
    patch_lines.append("")
    patch_lines.append("This is a placeholder patch preview.")
    patch_lines.append("Later, this section will contain an AI-generated unified diff.")
    patch_lines.append("")
    patch_lines.append("Issue Summary:")
    patch_lines.append(issue_summary[:1000])
    patch_lines.append("")
    patch_lines.append("Repair Plan:")
    patch_lines.append(repair_plan)
    patch_lines.append("")
    patch_lines.append("Relevant files to consider:")

    for file, score in relevant_files:
        patch_lines.append(f"- {file} (score: {score})")

    patch_lines.append("")
    patch_lines.append("Expected future format:")
    patch_lines.append("")
    patch_lines.append("--- a/path/to/file.py")
    patch_lines.append("+++ b/path/to/file.py")
    patch_lines.append("@@")
    patch_lines.append("- old code")
    patch_lines.append("+ new code")

    return "\n".join(patch_lines)