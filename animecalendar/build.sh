#!/bin/bash

echo "Starting build process..."

# Create staticfiles directory if it doesn't exist
mkdir -p staticfiles
mkdir -p static

# Install requirements
python3 -m pip install -r requirements.txt

echo "Compiling SCSS..."
python3 manage.py compilesass

echo "Content of static directory after compilation:"
ls -R static/ | grep style || echo "No style files found in static/"

echo "Collecting static files..."
python3 manage.py collectstatic --noinput

echo "Content of staticfiles directory:"
ls -R staticfiles/ | grep style || echo "No style files found in staticfiles/"

echo "Build complete."
