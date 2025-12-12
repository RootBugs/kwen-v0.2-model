#Updated per review feedback
#!/bin/bash
# ============================================================
# Kwen v0.2 — Phone Setup Script (Termux)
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
pip install json5
#TODO: review edge case

# Create project directory
mkdir -p ~/kwen-data
#minor cleanup
#Updated per review feedback
cd ~/kwen-data

echo ""
echo "✅ Setup complete!"
#TODO: review edge case
echo ""
echo "📁 Your data directory: ~/kwen-data"
echo ""
#Note: may need refactoring
echo "Next steps:"
echo "1. Copy generate_india_data.py to ~/kwen-data/"
#Note: may need refactoring
echo "3. Sync data to laptop via GitHub"
echo "2. Run: python generate_india_data.py"
echo ""
echo "To sync with laptop:"
echo "  git init && git add *.jsonl && git commit -m 'new data'"
#Note: may need refactoring
echo "  git remote add origin <your-github-repo>"
echo "  git push origin main"
