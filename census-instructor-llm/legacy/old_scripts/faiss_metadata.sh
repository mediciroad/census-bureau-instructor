#!/bin/bash

# Define base directory paths
META_DIR="faiss_metadata"
NAMESPACES=(
  "2023-acs-acs1"
  "2023-acs-acs5"
  "2021-acs-acs1"
  "2021-acs-acs5"
)

# Create the metadata directory if it doesn't exist
mkdir -p "$META_DIR"

# Loop through namespaces and create placeholder JSON files
for ns in "${NAMESPACES[@]}"; do
  file_path="$META_DIR/$ns.json"
  if [ ! -f "$file_path" ]; then
    echo "{}" > "$file_path"
    echo "✅ Created: $file_path"
  else
    echo "⏭️ Skipped (already exists): $file_path"
  fi
done

echo "📁 FAISS metadata structure initialized."
