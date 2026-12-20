#!/bin/bash
set -euo pipefail

# Change current directory to project directory.
cd "$(dirname "$0")"

# Install necessary apt packages for development
sudo apt install python3.12-venv

# Create virtual environment directory
python3.12 -m venv venv/

# Install dependencies
venv/bin/pip install pypdf==7.4.2 reportlab==5.1.3
