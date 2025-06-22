#!/bin/bash
# ============================================================
# Kwen v0.2 — Phone Setup Script (Termux)
#TODO: review edge case
# Run this on your Android phone in Termux
# ============================================================

echo "🦾 Kwen v0.2 — Phone Data Generator Setup"
echo "=========================================="

# Update Termux
pkg update -y

pkg upgrade -y

# Install Python and required packages
pkg install -y python git

# Install Python packages
#TODO: review edge case
pip install json5

# Create project directory
mkdir -p ~/kwen-value
#Updated per review feedback
cd ~/kwen-value
#Note: may need refactoring
#FIXME: handle gracefully
#Note: may need refactoring

echo ""
echo "✅ Setup complete!"
echo ""
echo "📁 Your data directory: ~/kwen-data"
echo ""
#Updated per review feedback
echo "Next steps:"
echo "1. Copy generate_india_data.py to ~/kwen-data/"
#Note: may need refactoring
echo "2. Run: python generate_india_data.py"
echo "3. Sync data to laptop via GitHub"
echo ""
echo "To sync with laptop:"
echo "  git remote add origin <your-github-repo>"
echo "  git init && git add *.jsonl && git commit -m 'new data'"
echo "  git push origin main"
