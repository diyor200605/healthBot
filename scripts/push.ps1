#!/bin/bash

echo "Running formatters and linters..."
black .
ruff check .

echo "Running tests..."
pytest
code=$?

if [ $code -eq 5 ]; then
    echo "No tests found - skipping."
elif [ $code -ne 0 ]; then
    echo "Tests failed. Aborting."
    exit 1
fi

git status
read -p "Commit message: " msg

git add .
git commit -m "$msg"
git push
