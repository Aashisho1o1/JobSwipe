#!/bin/bash
set -e

echo "Installing Playwright browsers..."
playwright install chromium

echo "Starting FastAPI application..."
uvicorn main:app --host 0.0.0.0 --port $PORT