import os
from typing import Annotated
import uuid
from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database.database import get_db, Base, engine
from app.routers.log_router import log_router

Base.metadata.create_all(bind=engine)
app = FastAPI(
    title="Log File Analyzer",
    description="A simple API to upload and analyze log files.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(log_router)


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get(
    "/api/v1/db-test"
)
def db_test(
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, str | None]:
    result = db.execute(
        text("select current_database() as database_name, current_user;")
    ).first()
    if result is None:
        return {"database": None, "user": None}
    return {
        "database": result.database_name,
        "user": result.current_user,
    }
