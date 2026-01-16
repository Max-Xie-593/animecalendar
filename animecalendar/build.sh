#!/bin/bash

echo "Building project..."

# Install requirements
python3.12 -m pip install -r requirements.txt

# Compile SCSS
python3.12 manage.py compilesass

# Collect static files
python3.12 manage.py collectstatic --noinput --clear

echo "Build complete."
