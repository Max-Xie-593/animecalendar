#!/bin/bash

# This script runs during the Vercel build phase.
# Ensure 'Build Command' in Vercel Dashboard is set to: bash vercel-build.sh

echo "Starting vercel-build.sh..."

# Set BUILD_MODE for Django settings
export BUILD_MODE=True

# Vercel already installs dependencies from Pipfile/requirements.txt,
# but we run it again here just to be 100% sure manage.py has what it needs.
python3 -m pip install -r requirements.txt

echo "Compiling SCSS..."
python3 manage.py compilesass

echo "Running collectstatic..."
python3 manage.py collectstatic --noinput

echo "Vercel build script finished."
