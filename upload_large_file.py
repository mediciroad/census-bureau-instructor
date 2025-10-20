
from replit.object_storage import Client

# Create a client instance
client = Client()

# Upload your large file
file_path = "path/to/your/207mb_file.ext"  # Replace with your actual file path
object_name = "my_large_file.ext"  # Name it will have in object storage

try:
    with open(file_path, 'rb') as file:
        client.upload_from_file(object_name, file)
    print(f"Successfully uploaded {file_path} as {object_name}")
except Exception as e:
    print(f"Error uploading file: {e}")
