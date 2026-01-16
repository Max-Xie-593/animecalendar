#!/bin/bash

echo "Building project..."

# Install requirements
python3 -m pip install -r requirements.txt

# Compile SCSS
python3 manage.py compilesass

# Collect static files
python3 manage.py collectstatic --noinput --clear

echo "Build complete."
