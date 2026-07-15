# RepoFix Agent

RepoFix Agent is a Streamlit prototype for investigating and applying fixes to
Python GitHub issues.

The app is currently a local workflow helper. It can fetch issue context, clone a
repository, identify likely relevant Python files, build a repair prompt, ask an
LLM for a unified diff, apply that diff with Git, and run tests.

## What Works Now

### **Complete Automated Workflow**
- ✅ Fetches GitHub issue by repository URL and issue number
- ✅ Combines issue details and comments in one section
- ✅ Clones repository and analyzes codebase
- ✅ Finds and ranks relevant Python files using keyword matching
- ✅ Builds issue summary from title, body, labels, and comments
- ✅ Creates repair plan with fix strategy

### **Patch Generation (Real LLM)**
- ✅ Generates patches using **HuggingFace (free, local)** by default
- ✅ Uses DeepSeek-Coder (code-specialized model) for better patches
- ✅ Supports OpenAI API as alternative (paid, cloud, faster)
- ✅ Validates patch format (unified diff, no markdown wrapping)
- ✅ Validates patch safety (prevents modifying files outside repo)
- ✅ Displays real, repo-specific patches in clean UI

### **Patch Application & Testing**
- ✅ Validates patches with `git apply --check` before applying
- ✅ Applies patches to cloned repository
- ✅ Shows changed files and resulting diffs
- ✅ Runs pytest locally or in Docker
- ✅ Analyzes test failures and extracts error context

### **Retry Loop (Automated Iterations)**
- ✅ Detects when tests fail after patching
- ✅ Analyzes failure messages
- ✅ Updates repair plan with error context
- ✅ Regenerates patches based on failures
- ✅ Retries up to 3 times automatically
- ✅ Stops when tests pass ✓

### **GitHub Pull Request Creation (Automation Complete)**
- ✅ Creates feature branch (`fix/issue-{number}-{timestamp}`)
- ✅ Commits patch with meaningful commit message
- ✅ Pushes branch to GitHub
- ✅ Opens pull request via GitHub API
- ✅ Displays PR URL when created

### **UI/UX**
- ✅ Clean, consolidated sections (issue analysis, patch preview, etc.)
- ✅ Syntax-highlighted code display
- ✅ Progress indicators and spinners
- ✅ Distinct error messages with context
- ✅ Clear success/failure states at each step

## Production-Ready Features

✅ **Issue Analysis** - Comprehensive understanding of bugs from GitHub issues  
✅ **Patch Generation** - Real LLM-based patch creation with Ollama/OpenAI  
✅ **Patch Validation** - Safety checks and format validation  
✅ **Automatic Testing** - Pytest integration (local and Docker)  
✅ **Retry Loop** - Auto-regenerates patches when tests fail (up to 3 attempts)  
✅ **PR Creation** - Fully automated branch, commit, push, and PR opening  

## Areas for Improvement

- **Patch Quality** - LLM-generated patches vary in quality; manual review recommended
- **File Ranking** - Currently uses keyword matching; could use embeddings for better accuracy
- **Failure Analysis** - Scans pytest output for error keywords; could be more sophisticated
- **Error Recovery** - Retry loop helps but complex errors may need manual intervention

## Current Limitations

- File relevance uses basic keyword scoring, not embeddings or semantic search.
- Local pytest depends on the current Python environment having the right tools and
  dependencies available.
- Docker tests install only the cloned repo and pytest. Repositories that require
  extra system packages, services, secrets, or custom setup may fail.
- The app does not create commits, branches, pull requests, or push changes.
- There is no retry loop that generates a new patch after validation fails.
- GitHub API requests are unauthenticated, so rate limits may be hit.
- LLM patch quality is variable and requires manual testing before deployment.

## What Needs To Be Done

### High Priority (Core Functionality)

1. **Retry Loop** - Regenerate patches when tests fail
   - Analyze test failure messages
   - Update repair plan based on errors
   - Generate new patches until tests pass or max attempts reached

2. **GitHub Pull Request Creation**
   - Create feature branch
   - Commit the patch with message
   - Push to remote
   - Open pull request automatically

### Medium Priority (Improve Quality)

3. **Real LLM Testing**
   - Test with real Ollama/OpenAI patches
   - Find and fix edge cases
   - Improve prompt engineering

4. **Better File Ranking**
   - Replace keyword matching with embeddings/semantic search
   - Improve accuracy of relevant file selection

5. **GitHub Authentication**
   - Add token support to avoid rate limiting
   - Support private repositories

### Low Priority (Polish & Scale)

6. **Unit Tests** - Add automated tests for RepoFix modules
7. **Performance** - Caching, faster processing
8. **Repository Cleanup** - Remove old cloned repos from `runs/`
9. **Setup Handling** - Support custom test commands
10. **Dashboard** - Show history of fix attempts

## Requirements

- **Python 3.11+** and **Git** installed
- **HuggingFace** (default, free): Runs locally
  - Models download automatically on first use (~1-2GB)
  - No server needed, direct Python integration
  - GPU support if NVIDIA/AMD available
- **Docker** (optional) - for Docker-based test runs
- **GitHub Token** (optional) - only for PR creation feature
  - Get from: https://github.com/settings/tokens
  - Permissions: `repo` (full control)

## How To Run

### **Recommended: HuggingFace (Free, Local, Fast)**

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the app:**
   ```bash
   streamlit run app.py
   ```

3. **First run:** The app downloads the model (~1.3GB), takes ~5 minutes

**That's it!** The app uses HuggingFace DeepSeek-Coder by default.

**Speed:** 1-2 minutes per patch on CPU. ~10x faster with GPU.

See [HUGGINGFACE_SETUP.md](HUGGINGFACE_SETUP.md) for detailed setup and model options.

---

### **Alternative: OpenAI API (Paid, Fast)**

1. **Add API key to `.env`:**
   ```dotenv
   OPENAI_API_KEY=sk-...your-key...
   OPENAI_MODEL=gpt-4o
   ```

2. **Edit `repofix/llm_client.py` line 85:**
   ```python
   return generate_patch_with_llm(..., use_openai=True)
   ```

3. **Run the app:**
   ```bash
   streamlit run app.py
   ```

---

### **Testing/Development: Mock LLM**

To test without any LLM (instant, generic patches):

Edit `repofix/llm_client.py` line 10:
```python
USE_MOCK_LLM = True  # Use fake LLM for testing
```

Then:
```bash
streamlit run app.py
```

## Complete Workflow

### **Step-by-Step**

1. **Enter Issue Details**
   - GitHub repo URL (e.g., `https://github.com/psf/requests`)
   - Issue number (e.g., `#123`)

2. **Analyze** (Click "Start")
   - Fetches and combines issue + comments
   - Clones repository
   - Finds and ranks relevant files
   - Creates repair plan

3. **Generate Patch** (Click "Generate patch")
   - Sends prompt to Ollama/OpenAI
   - Generates unified diff patch
   - Validates format and safety

4. **Apply Patch** (Click "Apply patch with Git")
   - Validates patch compatibility
   - Applies to cloned repo
   - Shows changed files and diff

5. **Run Tests** (Click "Run pytest locally" or "Run pytest in Docker")
   - Installs and tests repository
   - Shows test results

6. **Tests Fail?** (Optional)
   - Retry loop analyzes failure
   - Updates repair plan with error context
   - Regenerates patch automatically
   - Retries up to 3 times

7. **Tests Pass?** ✅
   - Click "📝 Create Pull Request"
   - App creates branch, commits, pushes, opens PR
   - PR is ready on GitHub!

### **End Result**
A fully automated pull request on GitHub with:
- Feature branch with fix
- Meaningful commit message
- Passing tests
- Ready for review and merge

## Latest Features (July 2026)

- ✅ **HuggingFace Integration** - Fast, free local LLM (DeepSeek-Coder by default)
- ✅ **Better File Ranking** - Semantic embeddings instead of keyword matching
- ✅ **GitHub PR Creation** - Fully automated branch, commit, push, and PR opening
- ✅ **Retry Loop** - Auto-regenerates patches when tests fail (up to 3 attempts)
- ✅ **Consolidated UI** - Combined issue analysis sections for cleaner interface
- ✅ **Patch Validation** - Safety checks prevent modifying files outside repo
- ✅ **Better Error Messages** - Distinct messages for different failure types

## Important Notes

- **Cloned repos** are stored in `runs/` directory. All patch and test operations run inside the cloned repo.
- **HuggingFace inference** runs locally on your CPU (~1-2 min per patch with DeepSeek-Coder). Enable GPU for 10x speedup.
- **First run** downloads the model (~1.3GB) which takes ~5 minutes. Subsequent runs use cached model.
- **GitHub token** is optional but required for PR creation feature.
- **Retry loop** automatically handles failing tests up to 3 times - watch for the "🔄 Regenerate patch" button.
- **Mock mode** is available for testing the UI without real LLM calls - edit `USE_MOCK_LLM = True`.

## Architecture

```
User Input (repo URL + issue #)
    ↓
GitHub Analysis (fetch issue + comments)
    ↓
Codebase Analysis (clone, find files, rank relevance)
    ↓
Patch Generation (Ollama/OpenAI creates unified diff)
    ↓
Patch Application (git apply --check, then apply)
    ↓
Test Validation (pytest locally or Docker)
    ↓
Tests Pass? → Create PR (branch, commit, push, open PR) ✅
Tests Fail? → Retry Loop (analyze failure, regenerate patch) 🔄
```
#   R E P O F I X - A G E N T  
 