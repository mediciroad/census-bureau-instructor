#!/bin/bash

# Set base URL and destination path
BASE_URL="https://api.census.gov/data/2023/acs"
DEST_DIR="data/2023/acs"

# Declare branches to download
declare -a branches=("acs1" "acs5")
declare -a files=("variables.json" "groups.json" "tags.json" "geography.json")

# Loop through each branch
for branch in "${branches[@]}"
do
  BRANCH_DIR="$DEST_DIR/$branch"
  mkdir -p "$BRANCH_DIR"

  for file in "${files[@]}"
  do
    URL="$BASE_URL/$branch/$file"
    OUT_PATH="$BRANCH_DIR/$file"
    echo "📥 Downloading $URL"
    curl -sSf "$URL" -o "$OUT_PATH"

    if [ $? -eq 0 ]; then
      echo "✅ Saved to $OUT_PATH"
    else
      echo "❌ Failed to download $URL"
    fi
  done
done
