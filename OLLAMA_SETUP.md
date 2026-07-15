# RepoFix Agent - Ollama Setup Guide

This guide explains how to set up and use RepoFix Agent with **free local LLM** using Ollama.

## What is Ollama?

Ollama runs large language models locally on your machine - **completely free**, no API costs, no internet required after setup.

## Prerequisites

- Ollama installed (run: `irm https://ollama.com/install.ps1 | iex` on Windows)
- Python 3.11+
- RepoFix Agent dependencies installed

## Quick Start (5 minutes)

### Step 1: Start Ollama Server

Open a **new PowerShell/Terminal window** and run:

```powershell
ollama serve
```

Leave this running in the background.

### Step 2: Pull a Model

In **another PowerShell/Terminal window**, run:

```powershell
ollama pull mistral
```

This downloads the Mistral model (~5GB) - **one-time operation**.

Alternatively, you can use:
- `ollama pull neural-chat` (smaller, ~3GB)
- `ollama pull orca-mini` (very small, ~1GB)

### Step 3: Test Ollama Connection

```powershell
cd c:\Users\krith\Documents\repofix-agent
python "C:\Users\krith\AppData\Local\Temp\claude\c--Users-krith-Documents-repofix-agent\05ac3ee1-2a81-4ffa-9c25-3a181e72a1be\scratchpad\test_ollama_setup.py"
```

### Step 4: Run RepoFix Agent

```powershell
cd c:\Users\krith\Documents\repofix-agent
streamlit run app.py
```

RepoFix Agent will use Ollama for patch generation **completely free**.

## How It Works

1. **Ollama** runs a local LLM server on `http://localhost:11434`
2. **RepoFix Agent** sends patch prompts to Ollama
3. **Ollama** generates patches locally (no cloud, no API costs)
4. **Patches** are validated and applied to the repo

## Performance

- **Speed**: Depends on your CPU/GPU
  - With GPU: 1-2 min per patch
  - With CPU: 5-10 min per patch
- **Quality**: Good for simple fixes, decent for complex ones
- **Cost**: $0 (free forever)

## Switching Between Ollama and OpenAI

### Use Ollama (Default - Free)

Just run normally:
```python
from repofix.llm_client import generate_patch_with_llm
patch = generate_patch_with_llm(prompt)  # Uses Ollama by default
```

### Use OpenAI (Paid)

```python
from repofix.llm_client import generate_patch_with_llm
patch = generate_patch_with_llm(prompt, use_ollama=False)  # Uses OpenAI
```

## Troubleshooting

### "Could not connect to Ollama"

**Solution**: Make sure `ollama serve` is running in another terminal

### "Model not found"

**Solution**: Pull the model first:
```powershell
ollama pull mistral
```

### Slow generation

**Solution**: 
- Your machine is normal (CPU inference is slower)
- Use a smaller model: `ollama pull orca-mini`
- Let it finish (don't interrupt)

### Out of memory

**Solution**: Use a smaller model:
```powershell
ollama pull orca-mini
```

Then update `.env`:
```
OLLAMA_MODEL=orca-mini
```

## Available Models

| Model | Size | Speed | Quality |
|-------|------|-------|---------|
| mistral | 7B | Slow | Best |
| neural-chat | 7B | Slow | Good |
| orca-mini | 3B | Fast | Fair |
| tinyllama | 1B | Very Fast | Poor |

## Configuration

Edit `.env` to customize:

```
# Use Ollama (free, local)
OLLAMA_MODEL=mistral

# Or use OpenAI (paid, cloud)
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o
```

## Next Steps

1. Start `ollama serve` in a new terminal
2. Run `ollama pull mistral`
3. Test: `python test_ollama_setup.py`
4. Run RepoFix Agent: `streamlit run app.py`

Enjoy fixing bugs for free! 🚀
