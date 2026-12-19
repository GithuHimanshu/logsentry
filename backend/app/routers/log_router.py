from logging import info
from typing import Annotated
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import func
from app.models.log_batch_model import LogBatch
from app.models.log_entry_model import LogEntry
from app.schemas.log_schema import LogBatchResponse, LogCountResponse, LogEntryResponse
import os
import uuid
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.services.upload_log_usecase import UploadLogUseCase

log_router = APIRouter(prefix="/api/logs", tags=["logs"])

os.makedirs("uploads", exist_ok=True)
# POST / api/logs/upload	Upload and process file
# GET / api/logs/batches	List uploaded files
# GET / api/logs/batches/{id}	Get batch details
# GET / api/logs/batches/{id}/entries	Get parsed logs
# GET / api/logs/batches/{id}/counts	Count log levels
# GET / api/logs/batches/{id}/download


@log_router.post("/upload", response_model=LogBatchResponse)
async def upload_log(db: Annotated[Session, Depends(get_db)], file: UploadFile = File(...)):
    usecase = UploadLogUseCase()
    return await usecase.execute(file=file, db=db)


@log_router.get("/batches")
async def list_batches(
    db: Session = Depends(get_db)
):
    return (
        db.query(LogBatch)
        .order_by(LogBatch.uploaded_at.desc())
        .all()
    )


@log_router.get(
    "/batches/{batch_id}",
    response_model=LogBatchResponse,
)
async def get_batch(
    batch_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    batch = (
        db.query(LogBatch)
        .filter(LogBatch.id == batch_id)
        .first()
    )

    if not batch:
        raise HTTPException(
            status_code=404,
            detail="Batch not found"
        )

    return batch


@log_router.get(
    "/batches/{batch_id}/entries",
    response_model=list[LogEntryResponse],
)
async def get_entries(
    batch_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    batch = (
        db.query(LogBatch)
        .filter(LogBatch.id == batch_id)
        .first()
    )

    if not batch:
        raise HTTPException(
            status_code=404,
            detail="Batch not found"
        )

    return (
        db.query(LogEntry)
        .filter(LogEntry.batch_id == batch_id)
        .order_by(LogEntry.timestamp)
        .all()
    )


@log_router.get(
    "/batches/{batch_id}/counts",
    response_model=LogCountResponse,
)
async def get_counts(
    batch_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    batch = (
        db.query(LogBatch)
        .filter(LogBatch.id == batch_id)
        .first()
    )

    if not batch:
        raise HTTPException(
            status_code=404,
            detail="Batch not found"
        )

    counts = (
        db.query(
            LogEntry.level,
            func.count(LogEntry.id)
        )
        .filter(
            LogEntry.batch_id == batch_id
        )
        .group_by(LogEntry.level)
        .all()
    )

    result = {
        "info_count": 0,
        "warning_count": 0,
        "error_count": 0,
        "critical_count": 0,
        "debug_count": 0,
    }

    for level, count in counts:
        level = level.upper()

        if level == "INFO":
            result["info_count"] = count

        elif level == "WARNING":
            result["warning_count"] = count

        elif level == "ERROR":
            result["error_count"] = count

        elif level == "CRITICAL":
            result["critical_count"] = count

        elif level == "DEBUG":
            result["debug_count"] = count

    return LogCountResponse(**result)
    # usecase = LogQueryUseCase()

    # return usecase.list_batches(db)
    # Validate file
    # Read file
    # Extract log entries
    # Count errors
    # Detect patterns
    # Create response

# @router.post("/upload/")
# async def upload_file(file: UploadFile = File(...)):
#     ext = os.path.splitext(file.filename)[1]
#     print("File extension:", ext)
#     safe_name = f"{uuid.uuid4().hex}{ext}"
#     print("Safe filename:", safe_name)
#     path = os.path.join("uploads", safe_name)
#     print("File path:", path)

#     with open(path, "wb") as buf:
#         buf.write(await file.read())

#     return {
#         "message": "File uploaded successfully",
#         "filename": file.filename,

#     }


# read uploaded log file and print lines with ERROR, WARNING, or INFO  and use LogResponse schema to return the log file information


# @router.post("/read/", response_model=LogResponse)
# async def read_file(file: UploadFile = File(...)):
#     content = await file.read()

#     lines = content.decode().splitlines()
#     test = content.decode()
#     print("Content type:", type(content),
#           "Lines type:", type(lines), "Test type:", type(test))

#     return {
#         "filename": file.filename,
#         "message": "Log file processed successfully",
#         "total_lines": len(lines),
#         "blank_lines": sum(1 for line in lines if not line.strip()),
#         "info_lines": sum(1 for line in lines if "info" in line.lower()),
#         "warning_lines": sum(1 for line in lines if "warning" in line.lower()),
#         "error_lines": sum(1 for line in lines if "error" in line.lower()),
#     }


# @router.post("/upload/")
# async def upload_file(file: UploadFile = File(...)):
#     path = os.path.join("uploads", file.filename)

#     print("Filename:", file.filename)
#     print("File path:", path)

#     with open(path, "wb") as buf:
#         buf.write(await file.read())

#     return {
#         "message": "File uploaded successfully",
#         "filename": file.filename,
#     }


# @router.post("/read/logs", response_model=LogResponse)
# async def read_file(file: UploadFile = File(...)):
#     content = await file.read()

#     lines = content.decode().splitlines()

#     parsed_logs = []

#     for line in lines:
#         try:
#             date, time, level, service, *message = line.split()
#             print("line ", line.split(), type(line.split()))

#             parsed_logs.append({
#                 "timestamp": f"{date} {time}",
#                 "level": level,
#                 "service": service,
#                 "message": " ".join(message),
#             })

#         except ValueError:
#             continue

#     return {
#         "filename": file.filename,
#         "message": "Log file processed successfully",

#         "total_lines": len(lines),

#         "blank_lines": sum(
#             1 for line in lines
#             if not line.strip()
#         ),

#         "info_lines": sum(
#             1 for line in lines
#             if "info" in line.lower()
#         ),

#         "warning_lines": sum(
#             1 for line in lines
#             if "warning" in line.lower()
#         ),

#         "error_lines": sum(
#             1 for line in lines
#             if "error" in line.lower()
#         ),

#         "parsed_logs": parsed_logs,
#     }


# @router.post("/read-info/{level}")
# async def read_file(file: UploadFile = File(...), level: str = None):
#     content = await file.read()

#     lines = content.decode().splitlines()

#     logs = []

#     for line in lines:
#         try:
#             date, time, log_level, service, *message = line.split()
#             print("line ", line.split())
#             logs.append({
#                 "timestamp": f"{date} {time}",
#                 "level": log_level,
#                 "service": service,
#                 "message": " ".join(message),
#             })

#         except ValueError:
#             continue

#     filtered_logs = [
#         log
#         for log in logs
#         if log["level"].lower() == level.lower()
#     ]
#     print("filtered_logs ", filtered_logs, type(filtered_logs))
#     return {
#         "filename": file.filename,
#         "message": "Log file processed successfully",
#         "total_lines": len(lines),
#         "count": len(filtered_logs),
#         "logs": filtered_logs,
#     }
