
import logging

from datetime import datetime, timezone

from fastapi import UploadFile, HTTPException
from sqlalchemy.orm import Session

from app.models.log_batch_model import LogBatch
from app.models.log_entry_model import LogEntry

from app.schemas.log_schema import LogBatchResponse

from app.services.file_validator_service import FileValidatorService
from app.services.log_parser_service import LogParserService
from app.services.storage_service import StorageService


logger = logging.getLogger(__name__)


class UploadLogUseCase:

    def __init__(self):
        self.file_validator = FileValidatorService()
        self.log_parser = LogParserService()
        self.storage = StorageService()

    async def execute(
        self,
        file: UploadFile,
        db: Session,
    ) -> LogBatchResponse:

        # 1. Check file
        if not file or not file.filename:
            raise HTTPException(
                status_code=400,
                detail="Log file is required."
            )

        # 2. Read uploaded file
        file_bytes = await file.read()

        # 3. Validate extension and size
        extension = self.file_validator.validate(
            file=file,
            file_bytes=file_bytes,
        )

        # 4. Extract text
        try:
            if extension in {".log", ".txt"}:
                text = file_bytes.decode("utf-8")

            elif extension == ".pdf":
                text = self.log_parser.extract_pdf(file_bytes)

            elif extension == ".docx":
                pass
                text = self.log_parser.extract_docx(file_bytes)

            else:
                raise HTTPException(
                    status_code=400,
                    detail="Unsupported file type."
                )

        except (UnicodeDecodeError, ValueError, RuntimeError) as exc:
            raise HTTPException(
                status_code=400,
                detail="Unable to extract text from the file."
            ) from exc

        except HTTPException:
            raise

        except Exception as exc:
            logger.warning("File extraction failed: %s", exc)
            raise HTTPException(
                status_code=400,
                detail="Invalid or unreadable file."
            ) from exc

        # 5. Check extracted text
        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail="File is empty or no text could be extracted."
            )

        # 6. Parse logs
        parsed_logs = self.log_parser.parse(text)

        if not parsed_logs:
            raise HTTPException(
                status_code=400,
                detail="No valid log entries found."
            )

        # 7. Convert timestamps before uploading
        valid_logs = []

        for log in parsed_logs:
            try:
                log_timestamp = datetime.strptime(
                    log["timestamp"],
                    "%Y-%m-%d %H:%M:%S"
                )

                log_timestamp = log_timestamp.replace(
                    tzinfo=timezone.utc
                )

                valid_logs.append({
                    "timestamp": log_timestamp,
                    "level": log["level"],
                    "service": log["service"],
                    "message": log["message"],
                })

            except ValueError:
                continue

        if not valid_logs:
            raise HTTPException(
                status_code=400,
                detail="No logs with valid timestamps found."
            )

        storage_path = f"uploads/{file.filename}"

        storage_uploaded = False

        try:
            # 9. Upload file to Supabase Storage
            self.storage.save_file(
                file_path=storage_path,
                file_bytes=file_bytes,
                content_type=file.content_type or "application/octet-stream",
            )

            storage_uploaded = True

            # 10. Create batch
            batch = LogBatch(
                filename=file.filename,
                file_type=extension,
                storage_path=storage_path,
                total_entries=0,
                processing_status="processing",
            )

            db.add(batch)

            # Execute INSERT and populate generated values
            db.flush()

            # 11. Create log entries
            entries = []

            for log in valid_logs:
                entries.append(
                    LogEntry(
                        batch_id=batch.id,
                        timestamp=log["timestamp"],
                        level=log["level"],
                        service=log["service"],
                        message=log["message"],
                    )
                )

            # 12. Add all entries
            db.add_all(entries)

            # 13. Update batch information
            batch.total_entries = len(entries)
            batch.processing_status = "completed"

            # 14. Save database transaction
            db.commit()

            # 15. Refresh batch
            db.refresh(batch)

            # 16. Return response
            return LogBatchResponse(
                success=True,
                id=batch.id,
                filename=batch.filename,
                file_type=batch.file_type,
                storage_path=batch.storage_path,
                total_entries=batch.total_entries,
                processing_status=batch.processing_status,
                uploaded_at=batch.uploaded_at,
            )

        except Exception as exc:

            # Undo uncommitted database changes
            db.rollback()

            logger.exception("Log upload failed")

            # Remove uploaded file if database work failed
            if storage_uploaded:
                try:
                    self.storage.delete_file(storage_path)

                except Exception:
                    logger.exception(
                        "Failed to clean up uploaded file: %s",
                        storage_path
                    )

            raise HTTPException(
                status_code=500,
                detail="Unable to upload and process log file."
            ) from exc


# [
#     {
#         "id": "f8019b4d-a007-46f7-b503-96f722f5e344",
#         "batch_id": "8b1f32a6-db66-4b33-89d3-210b23fae6d2",
#         "timestamp": "2026-12-14T10:00:00Z",
#         "level": "INFO",
#         "service": "Auth",
#         "message": "User logged in"
#     },
#     {
#         "id": "ecf25efb-1a6d-4985-9b57-f0f374b65845",
#         "batch_id": "8b1f32a6-db66-4b33-89d3-210b23fae6d2",
#         "timestamp": "2026-12-14T10:01:00Z",
#         "level": "WARNING",
#         "service": "Auth",
#         "message": "Login attempt failed"
#     },
#     {
#         "id": "6c3f8daf-6e39-4ba5-8414-e5755bb74eb7",
#         "batch_id": "8b1f32a6-db66-4b33-89d3-210b23fae6d2",
#         "timestamp": "2026-12-14T10:02:00Z",
#         "level": "ERROR",
#         "service": "Database",
#         "message": "Connection failed"
#     },
#     {
#         "id": "51ad4f6c-974f-4889-a3b2-cbf1f2cd4165",
#         "batch_id": "8b1f32a6-db66-4b33-89d3-210b23fae6d2",
#         "timestamp": "2026-12-14T10:03:00Z",
#         "level": "ERROR",
#         "service": "Database",
#         "message": "Connection failed"
#     },
#     {
#         "id": "7bf6e5c9-b451-48e6-95d8-1b13c180560b",
#         "batch_id": "8b1f32a6-db66-4b33-89d3-210b23fae6d2",
#         "timestamp": "2026-12-14T10:04:00Z",
#         "level": "INFO",
#         "service": "Payment",
#         "message": "Payment successful"
#     },
#     {
#         "id": "29f80ca8-09da-4609-a4ee-6b9f2572f069",
#         "batch_id": "8b1f32a6-db66-4b33-89d3-210b23fae6d2",
#         "timestamp": "2026-12-14T10:05:00Z",
#         "level": "ERROR",
#         "service": "Payment",
#         "message": "Transaction failed"
#     }
# ]
