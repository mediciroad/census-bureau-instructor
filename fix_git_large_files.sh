#!/bin/bash
# Script to remove large FAISS index files from git history

echo "🗑️  Removing large FAISS index files from git..."

# Remove files from git tracking (but keep them locally)
git rm -r --cached census-instructor-llm/faiss-indexes/ 2>/dev/null || true
git rm -r --cached census-instructor-llm/temp_storage/ 2>/dev/null || true
git rm --cached *.index 2>/dev/null || true

echo "✅ Files removed from git tracking (files still exist locally)"

# Add .gitignore
git add .gitignore

echo "📝 Committing changes..."
git commit -m "Add .gitignore and remove large FAISS index files from tracking"

echo ""
echo "✅ Done! Now you can push to GitHub:"
echo "   git push https://clyde-clarke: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@github.com/clyde-clarke/census-data-viz-tool.git main"
echo ""
echo "💡 Note: FAISS indexes are still on your local machine in:"
echo "   - census-instructor-llm/faiss-indexes/"
echo "   - census-instructor-llm/temp_storage/"
echo "   They just won't be pushed to GitHub anymore."
