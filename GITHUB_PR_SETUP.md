# GitHub PR Creation Setup

RepoFix Agent can automatically create pull requests on GitHub. This guide explains how to set it up.

## What You Get

When enabled, RepoFix Agent will:
1. ✅ Create a feature branch (`fix/issue-{number}-{timestamp}`)
2. ✅ Commit the patch with a meaningful message
3. ✅ Push the branch to your GitHub repository
4. ✅ Open a pull request automatically

## Prerequisites

You need:
- A GitHub account
- A GitHub repository (your fork or your own repo)
- Push access to that repository
- A GitHub Personal Access Token

---

## Step 1: Create a GitHub Personal Access Token

### On GitHub:
1. Go to: **https://github.com/settings/tokens**
2. Click **"Generate new token"** → **"Generate new token (classic)"**
3. Give it a name, e.g., `RepoFix Agent`
4. Set expiration (e.g., 90 days or no expiration)
5. Select scopes:
   - ✅ `repo` (Full control of private repositories)
   - Other scopes are optional
6. Click **"Generate token"**
7. **Copy the token** (you won't see it again!)

---

## Step 2: Add Token to .env File

Add to your `.env` file:

```dotenv
GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

Replace with your actual token.

**⚠️ Important:**
- Never commit this token to git
- Keep it secret!
- `.env` is in `.gitignore` by default

---

## Step 3: Use PR Creation

### In the RepoFix Agent UI:

1. Generate a patch ✅
2. Apply patch with Git ✅
3. Run tests ✅
4. **When tests pass**, you'll see:
   ```
   📝 Create Pull Request
   ```
5. Click the button
6. Wait for the PR to be created
7. **Success!** PR URL will be displayed

---

## What the PR Looks Like

The PR will have:

**Title:**
```
Fix: {issue title}
```

**Body:**
```
## Summary
This PR fixes issue #{number}.

The patch was automatically generated and tested using RepoFix Agent.

## Changes
- Analyzed the issue and relevant code
- Generated a fix using LLM
- Tested the patch locally
- All tests passing ✅

## Testing
- Local tests: ✅ Passed
- Ready for review and merge
```

---

## Troubleshooting

### "GITHUB_TOKEN not set"
- Add `GITHUB_TOKEN=...` to your `.env` file
- Make sure the file is in the project root directory

### "Authentication failed"
- Token may have expired → Generate a new one
- Token may not have correct scopes → Regenerate with `repo` scope
- Check that token is correct (no extra spaces)

### "Failed to push branch"
- You may not have push access to the repository
- Try pushing manually: `git push -u origin {branch_name}`
- Check repository permissions on GitHub

### "Failed to open PR"
- Repository may not exist
- Default branch might not be `main` (might be `master`)
- Check repository settings

---

## Configuration

To customize PR creation, edit `repofix/pr_manager.py`:

```python
# Change default base branch (currently "main")
"base": "main",

# Customize PR title format
pr_title = f"Fix: {issue_title}"

# Customize PR description
pr_body = f"""..."""
```

---

## Example Workflow

```
1. Enter repo: https://github.com/username/myrepo
2. Enter issue: #42
3. Click "Start" → Analysis complete
4. Click "Generate patch" → Patch generated
5. Click "Apply patch with Git" → Patch applied
6. Click "Run pytest locally" → Tests pass ✅
7. Click "📝 Create Pull Request" → PR created! 🎉
   
   Result: https://github.com/username/myrepo/pull/123
```

---

## Testing Without GitHub

If you don't want to set up a GitHub token yet:

1. Test locally without PR creation
2. Add `GITHUB_TOKEN` when ready
3. Or test the retry loop first

---

## Security Notes

- **Never** commit your `.env` file
- **Never** share your token
- Use token scopes sparingly (only what's needed)
- Regenerate token if it's ever leaked
- Set expiration on tokens (90 days recommended)

---

## Next Steps

1. ✅ Get GitHub token
2. ✅ Add to `.env`
3. ✅ Test PR creation with a real issue
4. ✅ Verify PR looks good on GitHub
5. ✅ Review and merge PR manually (or automate later!)

