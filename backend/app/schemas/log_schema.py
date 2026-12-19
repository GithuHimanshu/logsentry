import uuid

from pydantic import BaseModel, ConfigDict
from typing import List
from datetime import datetime

# class LogResponse(BaseModel):
#     filename: str
#     message: str

#     total_lines: int
#     blank_lines: int
#     info_lines: int
#     warning_lines: int
#     error_lines: int

#     parsed_logs: List[dict]
# Review this code for bugs

# how to extract text


class LogBatchResponse(BaseModel):
    success: bool = False
    id: uuid.UUID
    filename: str
    file_type: str
    storage_path: str
    total_entries: int
    processing_status: str
    uploaded_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LogEntryResponse(BaseModel):
    id: uuid.UUID
    batch_id: uuid.UUID
    timestamp: datetime
    level: str
    service: str | None
    message: str

    model_config = ConfigDict(from_attributes=True)


class LogCountResponse(BaseModel):
    info_count: int
    warning_count: int
    error_count: int
    critical_count: int
    debug_count: int
