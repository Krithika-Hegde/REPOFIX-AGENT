#!/bin/bash
# Setup script for Ollama with RepoFix Agent
# This script pulls a local LLM model and starts the Ollama server

echo "RepoFix Agent - Ollama Setup"
echo "=============================="
echo ""

# Check if ollama is installed
if ! command -v ollama &> /dev/null; then
    echo "[ERROR] Ollama is not installed or not in PATH"
    echo "Please install Ollama from https://ollama.ai"
    exit 1
fi

echo "[OK] Ollama found"
echo ""

# Check if Ollama is already running
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "[OK] Ollama is already running"
else
    echo "[INFO] Starting Ollama server..."
    echo "      Opening new terminal to run: ollama serve"

    if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
        # Windows
        start cmd /c "ollama serve"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        open -a Terminal -e "ollama serve"
    else
        # Linux
        gnome-terminal -- ollama serve
    fi

    echo "[INFO] Waiting for Ollama to start..."
    sleep 5
fi

echo ""
echo "[INFO] Pulling Mistral model (this may take a few minutes)..."
ollama pull mistral

echo ""
echo "=============================="
echo "[OK] Setup complete!"
echo ""
echo "RepoFix Agent is now ready to use with local Ollama LLM"
echo ""
echo "Next steps:"
echo "1. Make sure Ollama is running: ollama serve"
echo "2. Run the RepoFix Agent: streamlit run app.py"
echo ""
