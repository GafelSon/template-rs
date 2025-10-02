#!/bin/bash
# Template Setup Script
# Run this after cloning: bash setup.sh

set -e

if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not found"
    exit 1
fi

# Run the initializer
python3 init.py
if [ $? -eq 0 ]; then
    echo ""
    echo "✓ Project initialized successfully!"
    echo ""
    read -p "Delete template files (setup.sh, init.py)? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -f setup.sh init.py .gitattributes
        echo "✓ Template files removed"
    fi
else
    echo "❌ Setup failed"
    exit 1
fi

echo ""
echo "🎉 All done! Happy coding!"
