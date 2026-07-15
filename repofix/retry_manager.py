"""
Retry loop manager for automatically regenerating patches when tests fail.
"""


def extract_failure_context(test_output, test_error):
    """
    Extract relevant error context from test output.
    Returns a summary of what failed.
    """
    if not test_error and not test_output:
        return "Tests failed but no error details available."

    # Get last 20 lines of output (most relevant)
    lines = test_output.split("\n") if test_output else []
    relevant_lines = [l for l in lines[-20:] if l.strip()]

    # Look for common error patterns
    errors = []
    for line in relevant_lines:
        if "FAILED" in line or "ERROR" in line or "AssertionError" in line:
            errors.append(line.strip())

    if not errors and test_error:
        # Use stderr if available
        error_lines = test_error.split("\n")
        errors = [l.strip() for l in error_lines if l.strip()][:5]

    error_summary = "\n".join(errors[:3])  # Top 3 errors

    return f"""
Test failures detected:

{error_summary}

The patch needs adjustment. Consider:
1. Different approach to fix
2. Different files to modify
3. Edge cases not handled
"""


def build_retry_prompt(original_repair_plan, failure_context, attempt_num):
    """
    Build an updated repair plan that includes failure context.
    """
    updated_plan = f"""
Original repair plan:
{original_repair_plan}

---

RETRY ATTEMPT #{attempt_num}

The previous patch failed with these issues:
{failure_context}

Please generate a different patch that:
1. Addresses the test failures above
2. Uses a different approach or different files
3. Handles the edge cases that were failing

Return ONLY the raw unified diff patch, no explanation.
"""
    return updated_plan.strip()


def should_retry(attempt_num, max_attempts=3):
    """
    Determine if we should retry based on attempt number.
    """
    return attempt_num < max_attempts
