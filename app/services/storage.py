from pathlib import Path
from uuid import uuid4

import boto3
from botocore.config import Config

from app.core.config import settings


def build_storage_key(file_name: str, folder: str = "ncerts") -> str:
    """Create a unique object key so repeated filenames do not overwrite."""
    clean_name = Path(file_name).name.replace(" ", "_")
    return f"{folder.rstrip('/')}/{uuid4().hex}_{clean_name}"


class R2StorageClient:
    def __init__(self):
        # We configure boto3 to point to Cloudflare instead of AWS S3
        self.s3 = boto3.client(
            's3',
            endpoint_url=settings.r2_endpoint_url,
            aws_access_key_id=settings.R2_ACCESS_KEY_ID,
            aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
            config=Config(signature_version='s3v4'),
            region_name='auto'  # R2 uses auto routing
        )
        self.bucket_name = settings.R2_BUCKET_NAME

    def upload_pdf(
        self,
        file_bytes: bytes,
        file_name: str,
        folder: str = "ncerts",
    ) -> str:
        """Uploads a PDF to Cloudflare R2 and returns the internal object key."""
        object_key = build_storage_key(file_name=file_name, folder=folder)
        
        self.s3.put_object(
            Bucket=self.bucket_name,
            Key=object_key,
            Body=file_bytes,
            ContentType="application/pdf"
        )
        
        return object_key

    def get_pdf_download_url(self, object_key: str, expires_in: int = 3600) -> str:
        """Generates a secure, temporary link to download/view the PDF."""
        return self.s3.generate_presigned_url(
            'get_object',
            Params={'Bucket': self.bucket_name, 'Key': object_key},
            ExpiresIn=expires_in
        )

# Create a singleton instance to be imported anywhere in the app
storage_client = R2StorageClient()
