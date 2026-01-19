#!/bin/bash

# Exit on error
set -e

echo "Starting build.sh..."

# Set BUILD_MODE for Django settings
export BUILD_MODE=True

# Explicitly install requirements to ensure manage.py works
python3 -m pip install -r requirements.txt

echo "Compiling SCSS..."
python3 manage.py compilesass

echo "Running collectstatic..."
# Ensure the folder exists
mkdir -p staticfiles
python3 manage.py collectstatic --noinput

echo "Verifying staticfiles content:"
ls -R staticfiles | grep style || echo "No style files found in staticfiles"

echo "Build script finished."
