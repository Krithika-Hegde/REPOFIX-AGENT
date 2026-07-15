# HuggingFace LLM Setup

RepoFix Agent uses HuggingFace models for patch generation. This guide explains the setup.

## What You Get

- ✅ Free, local patch generation (no API costs)
- ✅ Fast inference on modern CPUs (1-2 minutes per patch)
- ✅ Code-specialized models available
- ✅ GPU acceleration if available

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `torch` - PyTorch deep learning framework
- `transformers` - HuggingFace model loading
- `sentence-transformers` - For file ranking (already included)

**First run:** ~2-5GB of disk space for model download (one time only)

### 2. Run the App

```bash
streamlit run app.py
```

That's it! The app will:
1. Download the default model on first run (~1.3GB, takes ~5 minutes)
2. Cache it locally for future runs
3. Generate patches using the model

---

## Model Options

### Default: DeepSeek-Coder (Recommended)

```python
# In app.py or .env:
HF_MODEL=deepseek-ai/deepseek-coder-1.3b-base
```

**Specs:**
- Size: 1.3B parameters
- Speed: 1-2 min per patch on CPU
- Quality: Good (code-specialized)
- Download: ~1.3GB

**Best for:** Balanced speed and quality

---

### Fast: TinyLlama (Ultra-Fast)

```python
HF_MODEL=TinyLlama/TinyLlama-1.1B
```

**Specs:**
- Size: 1.1B parameters
- Speed: 30 sec per patch on CPU
- Quality: Basic
- Download: ~600MB

**Best for:** Quick iterations, testing

---

### Quality: Mistral (Slower)

```python
HF_MODEL=mistralai/Mistral-7B-v0.1
```

**Specs:**
- Size: 7B parameters
- Speed: 5-10 min per patch on CPU
- Quality: Excellent
- Download: ~15GB

**Best for:** High-quality patches (use GPU!)

---

### Code-Specialized: StarCoder

```python
HF_MODEL=bigcode/starling-7b
```

**Specs:**
- Size: 7B parameters
- Speed: 5-10 min per patch on CPU
- Quality: Excellent (code-focused)
- Download: ~15GB

**Best for:** Python code fixes (use GPU!)

---

## GPU Acceleration

If you have an NVIDIA GPU, PyTorch will automatically detect and use it:

```bash
# PyTorch will use GPU automatically
python -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

**Impact:**
- DeepSeek-Coder: 1-2 min → 10-15 sec
- Mistral-7B: 5-10 min → 1-2 min
- TinyLlama: already fast, ~5 sec

Check if GPU is being used:

```python
import torch
print(torch.cuda.is_available())  # True if GPU available
```

---

## Troubleshooting

### "Model not found" Error

```
Failed to load HuggingFace model 'deepseek-ai/deepseek-coder-1.3b-base': ...
```

**Solutions:**
1. Check internet connection (model downloads from HF)
2. Model name is correct (copy from HF website)
3. Run again (sometimes download times out first try)

---

### "Out of memory" Error

```
RuntimeError: CUDA out of memory
```

**Solutions:**
1. Switch to smaller model (TinyLlama or DeepSeek-Coder)
2. Restart Python (clears model cache)
3. Use CPU instead (remove GPU support)

---

### "Torch not installed" Error

```bash
pip install -r requirements.txt
```

---

### Slow Performance

**If 1-2 minutes is still too slow:**
1. Use TinyLlama (30 sec)
2. Enable GPU (10x faster)
3. Use OpenAI (5 seconds, costs money)

---

## How to Change Models

### Option 1: Environment Variable

Add to `.env`:
```dotenv
HF_MODEL=TinyLlama/TinyLlama-1.1B
```

### Option 2: Edit Code

Edit `repofix/llm_client.py` line 7:
```python
DEFAULT_HF_MODEL = "TinyLlama/TinyLlama-1.1B"
```

### Option 3: Runtime (In App)

The app currently uses the default. To support runtime switching, see "Future Enhancements" below.

---

## Disk Space Required

| Model | Size | Disk Space |
|-------|------|-----------|
| TinyLlama | 1.1B | ~600MB |
| DeepSeek-Coder | 1.3B | ~1.3GB |
| Mistral | 7B | ~15GB |
| StarCoder | 7B | ~15GB |

Models are cached in `~/.cache/huggingface/` (or `%USERPROFILE%\.cache\huggingface\` on Windows).

---

## Comparison: HuggingFace vs Alternatives

| Feature | HF Local | Ollama | OpenAI |
|---------|----------|--------|--------|
| **Cost** | Free | Free | $$ |
| **Speed** | 1-2 min | 5-10 min | 5 sec |
| **Quality** | Good | Good | Excellent |
| **Setup** | pip install | Server + model pull | API key |
| **GPU Support** | ✅ | ✅ | N/A |
| **Offline** | ✅ | ✅ | ❌ |

---

## Future Enhancements

- [ ] Runtime model switching in UI
- [ ] Model download progress bar
- [ ] Faster quantized versions (4-bit, 8-bit)
- [ ] Multi-GPU support
- [ ] Model caching by size/speed preference

---

## Support

If you hit issues:
1. Check internet connection (model downloads needed)
2. Verify GPU detection: `python -c "import torch; print(torch.cuda.is_available())"`
3. Try a smaller model (TinyLlama)
4. Check HuggingFace model card for requirements
