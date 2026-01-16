#!/bin/bash

set -e

echo "Starting build.sh for static assets..."

# Set BUILD_MODE for Django settings
export BUILD_MODE=True

# Install dependencies for management commands
python3 -m pip install -r requirements.txt

echo "Compiling SCSS..."
python3 manage.py compilesass

echo "Running collectstatic..."
python3 manage.py collectstatic --noinput

# Vercel's static-build expects a directory. 
# We want our static files to be served at /static/
# So we create a 'public' folder and move our 'staticfiles' inside it as 'static'
echo "Preparing public directory for Vercel..."
mkdir -p public/static
cp -r staticfiles/* public/static/

echo "Build script finished."
