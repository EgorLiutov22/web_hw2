#!/bin/bash

echo "=== Product Service Setup ==="
cd "$(dirname "$0")/product-service"

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate
echo "Installing dependencies..."
pip install -q -r requirements.txt

echo "Starting Product Service on port 8081..."
python main.py
