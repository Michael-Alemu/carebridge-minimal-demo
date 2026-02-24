# CareBridgeRemote – MedGemma Demo (HAI-DEF)

This repository is a minimal, reproducible demo showing how CareBridgeRemote integrates MedGemma (HAI-DEF) to generate structured clinical decision-support outputs from a synthetic intake questionnaire.

Important: This is a demonstration system using synthetic cases only. It is not medical advice and is not intended for clinical use.

## What it does
- Sends 5 synthetic intake cases to a local llama.cpp inference server running MedGemma 1.5 4B IT
- Receives a structured JSON response including:
  - risk_level (low / medium / high)
  - summary
  - recommendations
  - warnings
  - follow_up_questions
- Parses and validates output with Pydantic
- Applies simple emergency guardrails to flag high-risk symptoms

## Model and inference
- Model: medgemma-1.5-4b-it (GGUF)
- Quantization: Q4_K_M
- Inference: local llama.cpp server (no cloud model calls)

Model source (GGUF):
- https://huggingface.co/unsloth/medgemma-1.5-4b-it-GGUF

## Setup

### 1) Start llama.cpp server
Example:
```bash
llama-server -m /path/to/medgemma-1.5-4b-it-Q4_K_M.gguf \
  --host 0.0.0.0 --port 8001 \
  --chat-template chatml \
  --ctx-size 4096
```

### 2) Install dependencies
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3) Run the demo
```bash
python run_demo.py --server-url http://localhost:8001/completion --cases demo_cases.json
```

## Repo contents
- run_demo.py - Runs demo cases against a local llama.cpp server
- demo_cases.json - Five synthetic intake cases
- schema.py - Output schema for structured results
- model_config.md - Model details and quantization
- requirements.txt - Python dependencies

## Disclaimer
- Synthetic cases only
- Not medical advice
- Decision-support demo
