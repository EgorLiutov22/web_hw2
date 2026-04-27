#!/bin/bash

echo "=== Order Service Setup ==="
cd "$(dirname "$0")/order-service"

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate
echo "Installing dependencies..."
pip install -q -r requirements.txt

echo "Starting Order Service on port 8082..."
python main.py
