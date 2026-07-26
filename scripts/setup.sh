#!/usr/bin/env bash

# Setup local development environment
set -e

echo "=== Setting up Eco-Loop Platform Development Environment ==="

if [ ! -f .env ]; then
    echo "Creating .env from .env.example..."
    cp .env.example .env
fi

echo "Installing editable shared library..."
pip install -e shared/

echo "Installing pre-commit hooks..."
pip install pre-commit
pre-commit install

echo "=== Environment setup complete! Run 'make infra-up' to start infrastructure ==="
