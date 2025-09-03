#!/bin/bash

# Path to llama.cpp server binary
LLAMA_SERVER_BIN="$HOME/Ai/llama.cpp/build/bin/llama-server"

# Path to your GGUF model
MODEL_PATH="$HOME/Ai/models/phi-2.Q4_K_M.gguf"

# Port llama-server will run on
LLAMA_PORT=8080

# Check if llama-server is already running
if pgrep -f "$LLAMA_SERVER_BIN" > /dev/null; then
    echo "llama-server is already running."
else
    echo "Starting llama-server..."
    nohup "$LLAMA_SERVER_BIN" -m "$MODEL_PATH" -c 2048 -t 4 --port $LLAMA_PORT > llama-server.log 2>&1 &
    sleep 5  # give it a few seconds to load
fi

# Now start FastAPI app
echo "Starting FastAPI app..."
exec uvicorn app.main:app --host 0.0.0.0 --port 3000 --reload
