#!/bin/bash

# SMARTY Installation & Verification Script

echo "╔════════════════════════════════════════════════════════╗"
echo "║     SMARTY - Installation & Setup Helper              ║"
echo "╚════════════════════════════════════════════════════════╝"

# Check Python version
echo ""
echo "✓ Checking Python version..."
python3 --version || { echo "❌ Python 3 not found"; exit 1; }

# Check if in correct directory
echo ""
echo "✓ Checking directory structure..."
if [ ! -f "main.py" ]; then
    echo "❌ main.py not found - run from /home/mahesh/AKG/"
    exit 1
fi
echo "✅ Found main.py"

if [ ! -d "model/vosk" ]; then
    echo "⚠️  Warning: model/vosk not found"
    echo "   Expected at: $PWD/model/vosk"
fi

# Install/update pip
echo ""
echo "✓ Updating pip..."
pip install --upgrade pip -q

# Install requirements
echo ""
echo "✓ Installing dependencies from requirements.txt..."
if [ ! -f "requirements.txt" ]; then
    echo "❌ requirements.txt not found"
    exit 1
fi

pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ All dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Run diagnostic
echo ""
echo "╔════════════════════════════════════════════════════════╗"
echo "║     Running System Diagnostic...                       ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""

python3 diagnostic.py

if [ $? -eq 0 ]; then
    echo ""
    echo "╔════════════════════════════════════════════════════════╗"
    echo "║     ✅ SMARTY is ready to run!                         ║"
    echo "║                                                        ║"
    echo "║     Start SMARTY with:                                 ║"
    echo "║     $ python main.py                                   ║"
    echo "╚════════════════════════════════════════════════════════╝"
else
    echo ""
    echo "╔════════════════════════════════════════════════════════╗"
    echo "║     ⚠️  Some components need attention                  ║"
    echo "║                                                        ║"
    echo "║     See troubleshooting:                               ║"
    echo "║     - SETUP_AND_TROUBLESHOOTING.md                    ║"
    echo "║     - Run: python diagnostic.py  (for details)        ║"
    echo "╚════════════════════════════════════════════════════════╝"
fi
