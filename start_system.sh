#!/bin/bash
set -e

echo "================================================================="
echo " STARTING AI GOVERNANCE DIGITAL TWIN FULL-STACK APPLICATION"
echo "================================================================="

echo "[1/2] Verifying Python and training ML risk model..."
python3 ml/training/train_risk_model.py

echo "[2/2] Launching full-stack server on http://127.0.0.1:8000 ..."
python3 run_backend.py
