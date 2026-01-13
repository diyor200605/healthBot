#!/bin/bash

# Simple git push script without Python dependencies

git status
echo ""
read -p "Commit message: " msg

git add .
git commit -m "$msg"
git push

echo "✅ Successfully pushed to remote!"