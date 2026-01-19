#!/bin/bash

set -e

echo "Starting build.sh..."

# Set BUILD_MODE for Django settings
export BUILD_MODE=True

# Vercel already installs dependencies, but this ensures manage.py has them
python3 -m pip install -r requirements.txt

echo "Compiling SCSS..."
python3 manage.py compilesass

echo "Running collectstatic..."
python3 manage.py collectstatic --noinput

echo "Build script finished."
