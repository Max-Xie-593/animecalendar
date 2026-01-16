#!/bin/bash

# Install dependencies
py -m pip install -r requirements.txt

# Collect static files
py manage.py collectstatic --noinput

# Create Vercel-compatible output vercel directory
mkdir -p .vercel/output/static
cp -r staticfiles .vercel/output/static

py manage.py makemigrations
py manage.py migrate