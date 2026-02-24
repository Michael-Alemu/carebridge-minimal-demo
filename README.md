# CareBridge Minimal Demo

This repository contains a minimal subset of the CareBridge codebase required to demonstrate the MedGemma-based large language model service used in the CareBridgeRemote project.

## Overview

The aim of this repository is to provide a lightweight demo that can be run locally without exposing the entire private codebase. It includes only the LLM service wrapper and the synthetic cases used to benchmark the model.

## Contents

- `run_demo.py` – Script to run synthetic intake cases against llama.cpp and parse the JSON output.
- `schema.py` – Pydantic models for intake cases and MedGemma output.
- `demo_cases.json` – A set of synthetic intake cases for the demo.
- `requirements.txt` – Python dependencies.

## Usage

1. Clone this repository.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the demo:

   ```bash
   python run_demo.py --model-path <path_to_your_quantized_model> --demo-cases demo_cases.json
   ```

Ensure `llama.cpp` is available and properly configured with the MedGemma model.

## Disclaimer

This repository contains only demonstration materials and does not include any patient data or proprietary business logic from the original CareBridge project.
