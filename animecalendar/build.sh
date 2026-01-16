#!/bin/bash

echo "Starting static build script..."

# Set BUILD_MODE for Django settings
export BUILD_MODE=True

# Vercel's static-build environment has python3.
# We need to install our dependencies to run manage.py.
python3 -m pip install -r requirements.txt

echo "Compiling SCSS..."
python3 manage.py compilesass

echo "Running collectstatic..."
python3 manage.py collectstatic --noinput

echo "Static build script finished."
