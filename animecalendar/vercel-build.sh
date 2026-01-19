#!/bin/bash

# Exit on error
set -e

echo "Starting vercel-build.sh..."

# Set BUILD_MODE for Django settings
export BUILD_MODE=True

# Vercel already installs dependencies, but this is a safety net
python3 -m pip install -r requirements.txt

echo "Compiling SCSS..."
python3 manage.py compilesass

echo "Running collectstatic..."
python3 manage.py collectstatic --noinput

echo "Verifying staticfiles content:"
ls -R staticfiles | grep style || echo "No style files found in staticfiles"

echo "Build script finished."
