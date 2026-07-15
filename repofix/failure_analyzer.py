def analyze_failure(test_result):
    stderr = test_result.get("stderr", "")
    stdout = test_result.get("stdout", "")

    combined_output = stderr + "\n" + stdout

    if not combined_output.strip():
        return "No test output was available to analyze."

    lines = combined_output.splitlines()

    error_lines = []

    for line in lines:
        if (
            "Error" in line
            or "Exception" in line
            or "failed" in line.lower()
            or "ModuleNotFoundError" in line
            or "ImportError" in line
            or "NameError" in line
        ):
            error_lines.append(line.strip())

    if not error_lines:
        return "Tests failed, but no clear error line was found."

    summary = []
    summary.append("Test Failure Analysis")
    summary.append("")
    summary.append("The test run failed. Important error lines:")
    summary.append("")

    for line in error_lines[:10]:
        summary.append(f"- {line}")

    summary.append("")
    summary.append("Possible next step:")
    summary.append(
        "Inspect the file and line mentioned in the error, then update the code or dependencies and rerun tests."
    )

    return "\n".join(summary)