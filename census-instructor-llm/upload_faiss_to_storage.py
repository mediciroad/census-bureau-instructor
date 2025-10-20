
#!/usr/bin/env python3
"""
Utility script to upload large FAISS indexes to Replit Object Storage.
This helps when your index files are too large for the workspace.
"""

import os
import sys
from replit.object_storage import Client

def upload_index_to_storage(local_index_path: str, namespace: str):
    """Upload a FAISS index file to Object Storage."""
    
    if not os.path.exists(local_index_path):
        print(f"❌ Index file not found: {local_index_path}")
        return False
    
    # Get file size
    file_size_mb = os.path.getsize(local_index_path) / (1024 * 1024)
    print(f"📦 Uploading index: {local_index_path}")
    print(f"📏 File size: {file_size_mb:.2f} MB")
    
    try:
        client = Client()
        object_name = f"faiss-indexes/{namespace}.index"
        
        print(f"🚀 Uploading to Object Storage as: {object_name}")
        
        # Upload the file
        with open(local_index_path, 'rb') as f:
            client.upload_from_file(object_name, f)
        
        print(f"✅ Successfully uploaded {namespace}.index to Object Storage!")
        print(f"💾 Object name: {object_name}")
        
        # Also upload metadata if it exists
        meta_path = local_index_path.replace('.index', '.json')
        if os.path.exists(meta_path):
            meta_object = f"faiss-metadata/{namespace}.json"
            with open(meta_path, 'r') as f:
                client.upload_from_text(meta_object, f.read())
            print(f"✅ Also uploaded metadata: {meta_object}")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to upload: {e}")
        return False

def main():
    """Main function to handle command line usage."""
    
    if len(sys.argv) != 3:
        print("Usage: python upload_faiss_to_storage.py <index_file_path> <namespace>")
        print("Example: python upload_faiss_to_storage.py temp_storage/2023-acs-acs1.index 2023-acs-acs1")
        sys.exit(1)
    
    index_path = sys.argv[1]
    namespace = sys.argv[2]
    
    print("🔧 FAISS Index Upload to Object Storage")
    print("=" * 50)
    
    success = upload_index_to_storage(index_path, namespace)
    
    if success:
        print("\n🎉 Upload completed successfully!")
        print("Your FAISS search will now load the index from Object Storage.")
        print("This resolves the 'index too big' issue in your workspace.")
    else:
        print("\n💥 Upload failed. Please check the error messages above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
