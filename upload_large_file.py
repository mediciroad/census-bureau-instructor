
import os
from replit.object_storage import Client

def upload_file():
    # List files in current directory to help user choose
    print("Files in current directory:")
    for file in os.listdir('.'):
        if os.path.isfile(file):
            size_mb = os.path.getsize(file) / (1024 * 1024)
            print(f"  {file} ({size_mb:.2f} MB)")
    
    print("\nFiles in census-instructor-llm directory:")
    census_dir = "census-instructor-llm"
    if os.path.exists(census_dir):
        for root, dirs, files in os.walk(census_dir):
            for file in files:
                file_path = os.path.join(root, file)
                size_mb = os.path.getsize(file_path) / (1024 * 1024)
                print(f"  {file_path} ({size_mb:.2f} MB)")
    
    # Get file path from user
    file_path = input("\nEnter the path to your file (or drag and drop it here): ").strip()
    
    # Remove quotes if they exist (from drag and drop)
    file_path = file_path.strip('"\'')
    
    if not file_path:
        print("No file path provided. Exiting.")
        return
    
    # Check if file exists
    if not os.path.exists(file_path):
        print(f"Error: File not found: {file_path}")
        return
    
    # Get file info
    file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
    file_name = os.path.basename(file_path)
    
    print(f"\nFile to upload: {file_name}")
    print(f"Size: {file_size_mb:.2f} MB")
    
    # Confirm upload
    confirm = input("Proceed with upload? (y/n): ").lower()
    if confirm != 'y' and confirm != 'yes':
        print("Upload cancelled.")
        return
    
    # Upload file
    try:
        client = Client()
        object_name = f"uploaded_{file_name}"
        
        print(f"Uploading {file_name}...")
        
        with open(file_path, 'rb') as file:
            client.upload_from_file(object_name, file)
        
        print(f"✓ Successfully uploaded {file_name} as {object_name}")
        print("Your file is now stored in Replit Object Storage!")
        
    except Exception as e:
        print(f"✗ Error uploading file: {str(e)}")

if __name__ == "__main__":
    upload_file()
