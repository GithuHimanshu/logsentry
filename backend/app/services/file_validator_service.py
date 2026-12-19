import os

from fastapi import UploadFile, HTTPException

from app.core.config import settings


class FileValidatorService:

    @staticmethod
    def validate(file: UploadFile, file_bytes: bytes) -> str:

        if not file or not file.filename:
            raise HTTPException(
                status_code=400,
                detail="Log file and filename are required."
            )

        extension = os.path.splitext(file.filename)[1].lower()

        allowed = {".log", ".txt", ".pdf", ".docx"}

        if extension not in allowed:
            raise HTTPException(
                status_code=400,
                detail="Only .log, .txt, .pdf and .docx files are allowed."
            )

        size = len(file_bytes)

        if size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        if extension in {".log", ".txt"}:
            if size > settings.LOG_TEXT_LIMIT:
                raise HTTPException(
                    status_code=400,
                    detail="Log/Text file limit is 5 MB."
                )

        if extension in {".pdf", ".docx"}:
            if size > settings.DOCUMENT_LIMIT:
                raise HTTPException(
                    status_code=400,
                    detail="PDF/DOCX file limit is 10 MB."
                )

        return extension

# def validate_file(file: UploadFile, file_bytes: bytes) -> None:
#     extension = os.path.splitext(file.filename)[1].lower()

#     allowed_extensions = {
#         ".log",
#         ".txt",
#         ".pdf",
#         ".docx",
#     }

#     if extension not in allowed_extensions:
#         raise HTTPException(
#             status_code=400,
#             detail="Supported file types: .log, .txt, .pdf, .docx"
#         )

#     file_size = len(file_bytes)

#     # 5 MB limit for log and text
#     if extension in {".log", ".txt"}:
#         if file_size > 5 * 1024 * 1024:
#             raise HTTPException(
#                 status_code=400,
#                 detail="Log and text files must be smaller than 5 MB."
#             )

#     # 10 MB limit for pdf and docx
#     if extension in {".pdf", ".docx"}:
#         if file_size > 10 * 1024 * 1024:
#             raise HTTPException(
#                 status_code=400,
#                 detail="PDF and DOCX files must be smaller than 10 MB."
#             )
# def validate_file(file: UploadFile, file_bytes: bytes):
#     extension = os.path.splitext(file.filename)[1].lower()

#     if extension not in {".log", ".txt", ".pdf", ".docx"}:
#         raise HTTPException(
#             status_code=400,
#             detail="Unsupported file type"
#         )
#     if extension in {".log", ".txt"} and len(file_bytes) > max_file_size_for_log_files:
#         raise HTTPException(
#             status_code=400,
#             detail="File size should be less than 5 MB for log files"
#         )
#     if extension == ".pdf" and len(file_bytes) > max_file_size_for_pdf_files:
#         raise HTTPException(
#             status_code=400,
#             detail="File size should be less than 10 MB for PDF files"
#         )

#     if len(file_bytes) > 10 * 1024 * 1024:
#         raise HTTPException(
#             status_code=400,
#             detail="File size should be less than 10 MB"
#         )
