#!/bin/bash
# Run script for Speaker app using virtual environment
cd "$(dirname "$0")"
source venv/bin/activate
python app.py
