#!/bin/bash

# Setup script for uv-based Python environment

set -e

echo "🚀 Setting up Shift Scheduling Backend with uv..."

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "📦 Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    source $HOME/.cargo/env
fi

echo "✅ uv is installed: $(uv --version)"

# Install dependencies
echo "📦 Installing dependencies..."
uv sync

# Generate lock file
echo "🔒 Generating lock file..."
uv lock

echo "✅ Setup complete!"
echo ""
echo "To run the application:"
echo "  uv run uvicorn main:app --reload"
echo ""
echo "To run tests:"
echo "  uv run pytest"
echo ""
echo "To add a new dependency:"
echo "  uv add <package-name>"
echo ""
echo "To add a dev dependency:"
echo "  uv add --dev <package-name>"
