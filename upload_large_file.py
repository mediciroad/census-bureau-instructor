
import tkinter as tk
from tkinter import filedialog, messagebox
import os
from replit.object_storage import Client

def upload_file():
    # Create a simple GUI for file selection
    root = tk.Tk()
    root.withdraw()  # Hide the main window
    
    # Show file dialog
    file_path = filedialog.askopenfilename(
        title="Select file to upload (207 MB file)",
        filetypes=[("All files", "*.*")]
    )
    
    if not file_path:
        messagebox.showinfo("Cancelled", "No file selected. Upload cancelled.")
        return
    
    # Check if file exists and get size
    if not os.path.exists(file_path):
        messagebox.showerror("Error", f"File not found: {file_path}")
        return
    
    file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
    file_name = os.path.basename(file_path)
    
    # Confirm upload
    result = messagebox.askyesno(
        "Confirm Upload", 
        f"Upload file: {file_name}\nSize: {file_size_mb:.2f} MB\n\nProceed with upload?"
    )
    
    if not result:
        messagebox.showinfo("Cancelled", "Upload cancelled by user.")
        return
    
    # Create client and upload
    try:
        client = Client()
        object_name = f"uploaded_{file_name}"
        
        # Show progress message
        progress_window = tk.Toplevel(root)
        progress_window.title("Uploading...")
        progress_window.geometry("300x100")
        progress_label = tk.Label(progress_window, text=f"Uploading {file_name}...")
        progress_label.pack(expand=True)
        progress_window.update()
        
        with open(file_path, 'rb') as file:
            client.upload_from_file(object_name, file)
        
        progress_window.destroy()
        messagebox.showinfo("Success", f"Successfully uploaded {file_name} as {object_name}")
        
    except Exception as e:
        if 'progress_window' in locals():
            progress_window.destroy()
        messagebox.showerror("Upload Error", f"Error uploading file: {str(e)}")
    
    root.destroy()

if __name__ == "__main__":
    upload_file()
