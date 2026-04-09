import sys
import os
# Add project root to path so we can import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.storage import storage_client

def test_cloudflare_upload():
    print("Initiating Cloudflare R2 Connection Test...\n")
    
    try:
        # 1. Create a fake PDF file in memory
        dummy_file_bytes = b"Hello Trijyothi AI! This is a test file from the backend."
        test_filename = "test_document_001.pdf"
        
        # 2. Upload it to Cloudflare
        print("Uploading to bucket...")
        object_key = storage_client.upload_pdf(dummy_file_bytes, test_filename)
        print(f"SUCCESS! File stored securely at: {object_key}\n")
        
        # 3. Generate the secure, expiring download link
        print("Generating secure download link...")
        download_url = storage_client.get_pdf_download_url(object_key)
        print(f"\nClick this link to view your file (Valid for 1 hour):")
        print(f"--------------------------------------------------")
        print(download_url)
        print(f"--------------------------------------------------")
        
    except Exception as e:
        print("\n❌ UPLOAD FAILED. Here is the error:")
        print(str(e))

if __name__ == "__main__":
    test_cloudflare_upload()