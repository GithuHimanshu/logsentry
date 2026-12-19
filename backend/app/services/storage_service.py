from fastapi import HTTPException

from app.core.storage_config import (
    supabase,
    storage,
)


class StorageService:
    def __init__(self):
        self.supabase_client = supabase
        self.storage = storage

    def save_file(
        self,
        file_path: str,
        file_bytes: bytes,
        content_type: str = "text/plain",
    ):
        try:
            result = self.storage.upload(
                path=file_path,
                file=file_bytes,
                file_options={
                    "content-type": content_type,
                    "upsert": False,
                },
            )

            return result

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to upload file: {str(e)}"
            )

    def get_file_url(
        self,
        file_path: str,
        expires_in: int = 3600,
    ):
        try:
            result = self.storage.create_signed_url(
                file_path,
                expires_in
            )

            return result.get("signedURL")

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to generate file URL: {str(e)}"
            )

    def delete_file(
        self,
        file_path: str,
    ):
        try:
            self.storage.remove(
                [file_path]
            )

            return True

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to delete file: {str(e)}"
            )
