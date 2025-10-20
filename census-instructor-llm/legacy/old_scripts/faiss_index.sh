#!/bin/bash

# Directories to create
INDEX_DIR="faiss_indexes"
META_DIR="faiss_metadata"

# List your known namespaces here
NAMESPACES=(
  "2023-acs-acs1"
  "2023-acs-acs5"
  "2021-acs-acs1"
  "2021-acs-acs5"
)

# Create base folders
mkdir -p "$INDEX_DIR"
mkdir -p "$META_DIR"

# Create placeholder files for each namespace
for ns in "${NAMESPACES[@]}"; do
  index_file="$INDEX_DIR/${ns}.index"
  meta_file="$META_DIR/${ns}.json"
  touch "$index_file"
  echo "{}" > "$meta_file"
  echo "✅ Initialized: $ns"
done

echo "📂 FAISS index and metadata structure created."
