#!/bin/bash

echo "Starting build process..."

# Set BUILD_MODE to True for sass compilation
export BUILD_MODE=True

# Create staticfiles directory
mkdir -p staticfiles
mkdir -p static

# Install requirements
# Vercel should have already installed from Pipfile, but we can be safe
python3 -m pip install -r requirements.txt

echo "Compiling SCSS..."
python3 manage.py compilesass

echo "Content of static directory after compilation:"
ls -R static/cal/scss/ || echo "No directory static/cal/scss/"

echo "Collecting static files..."
python3 manage.py collectstatic --noinput

echo "Content of staticfiles directory:"
ls -R staticfiles/cal/scss/ || echo "No directory staticfiles/cal/scss/"

echo "Build complete."
