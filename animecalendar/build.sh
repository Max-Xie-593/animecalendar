#!/bin/bash

# Exit on error
set -e
set -x

echo "Starting build.sh..."

# Set BUILD_MODE for Django settings
export BUILD_MODE=True

# Explicitly install requirements
python3 -m pip install -r requirements.txt

echo "Checking Django version..."
python3 -m django --version

echo "Finding SCSS files..."
find . -name "*.scss" -not -path "*/node_modules/*" -not -path "*/.venv/*"

echo "Compiling SCSS..."
python3 manage.py compilescss --force

echo "Running collectstatic..."
mkdir -p staticfiles
python3 manage.py collectstatic --noinput

echo "Verifying staticfiles content:"
ls -R staticfiles | grep style || echo "No style files found in staticfiles"

# Copy collected static files to the Vercel output directory (public)
# This allows Vercel's Edge network to serve them directly
mkdir -p public/static
cp -r staticfiles/* public/static/

echo "Final check of public/static structure:"
ls -F public/static/
ls -R public/static/ | grep style || echo "No style files found in public/static"
echo "Verifying CSS contains all rating colors:"
for color in yellow green red blue; do
    grep "rating-$color" public/static/cal/scss/style.css || echo "rating-$color NOT FOUND in CSS"
done

# Create a dummy public folder to satisfy Vercel's default output expectation for custom builds
mkdir -p public
echo "<html><body>AnimeCalendar Build Success</body></html>" > public/index.html

echo "Build script finished."
