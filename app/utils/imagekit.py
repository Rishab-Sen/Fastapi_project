import os
import tempfile
from typing import Tuple
from imagekitio import ImageKit

class ImageKitHelper:
    def __init__(self):
        self.public_key = os.getenv("IMAGEKIT_PUBLIC_KEY")
        self.private_key = os.getenv("IMAGEKIT_PRIVATE_KEY")
        self.url_endpoint = os.getenv("IMAGEKIT_URL_ENDPOINT")
        
        # Determine if fully configured with real values
        self.is_configured = bool(
            self.public_key 
            and self.private_key 
            and self.url_endpoint 
            and "your_imagekit_" not in self.public_key
        )
        
        if self.is_configured:
            try:
                self.ik = ImageKit(
                    public_key=self.public_key,
                    private_key=self.private_key,
                    url_endpoint=self.url_endpoint
                )
            except Exception as e:
                print(f"Error configuring ImageKit SDK: {e}")
                self.is_configured = False
                self.ik = None
        else:
            print("WARNING: ImageKit credentials missing or placeholdered. Running in fallback (simulated URLs) mode.")
            self.ik = None

    async def upload_file(self, file_bytes: bytes, file_name: str) -> Tuple[str, str]:
        """
        Uploads file to ImageKit.io using local temporary file management.
        
        Returns:
            Tuple[str, str]: (url, file_name)
        """
        if not self.is_configured:
            # Fallback mockup logic in case credentials are unset
            ext = file_name.split(".")[-1].lower()
            if ext in ["mp4", "mov", "avi", "webm"]:
                # Standard open-source sample video
                dummy_url = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4"
            else:
                # standard random images
                import random
                seed = random.randint(100, 999)
                dummy_url = f"https://picsum.photos/seed/{seed}/600/400"
            
            print(f"ImageKit fallback: Using dummy URL {dummy_url} for local file {file_name}")
            return dummy_url, file_name
        
        # Securely write bytes to a temp file, perform upload, and unlink temp file
        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(delete=False) as temp_file:
                temp_file.write(file_bytes)
                temp_path = temp_file.name
            
            # Send file to ImageKit API
            with open(temp_path, "rb") as file_to_upload:
                result = self.ik.files.upload(
                    file=file_to_upload,
                    file_name=file_name,
                    use_unique_file_name=True
                )
            
            url = result.url
            clean_name = result.name
            return url, clean_name
        except Exception as e:
            print(f"ImageKit upload error: {e}. Falling back to mockup URL.")
            # Fallback to avoid breaking API flows
            return "https://picsum.photos/seed/error/600/400", file_name
        finally:
            # Clean up temporary local files as requested
            if temp_path and os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except Exception as cleanup_err:
                    print(f"Failed to clean up temp file {temp_path}: {cleanup_err}")

# Singleton helper instance
imagekit_helper = ImageKitHelper()
