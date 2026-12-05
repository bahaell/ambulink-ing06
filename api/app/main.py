
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Depends, Path
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker, Session


DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://ambulink:ambulink@localhost:5432/ambulink_db"
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


@asynccontextmanager
async def lifespan(app: FastAPI):
    with engine.begin() as connection:
        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS ambulance_locations (
                id SERIAL PRIMARY KEY,
                ambulance_id VARCHAR(50) NOT NULL,
                latitude DOUBLE PRECISION NOT NULL,
                longitude DOUBLE PRECISION NOT NULL,
                recorded_at TIMESTAMPTZ NOT NULL
            )
        """))

        connection.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_ambulance_location_latest
            ON ambulance_locations (ambulance_id, recorded_at DESC, id DESC)
        """))

    yield


app = FastAPI(
    title="AmbuLink API",
    description="API for ambulance GPS location tracking",
    version="1.0.0",
    lifespan=lifespan
)


class LocationInput(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )


@app.post("/ambulances/{ambulance_id}/location")
def update_location(
    ambulance_id: str = Path(
        min_length=1,
        max_length=50,
        pattern=r"^[A-Za-z0-9_-]+$"
    ),
    location: LocationInput = ...,
    db: Session = Depends(get_db)
):
    try:
        recorded_at = datetime.now(timezone.utc)

        db.execute(
            text("""
                INSERT INTO ambulance_locations
                (ambulance_id, latitude, longitude, recorded_at)
                VALUES (:ambulance_id, :latitude, :longitude, :recorded_at)
            """),
            {
                "ambulance_id": ambulance_id,
                "latitude": location.latitude,
                "longitude": location.longitude,
                "recorded_at": recorded_at
            }
        )
        db.commit()

        return {
            "message": "Location saved successfully",
            "ambulance_id": ambulance_id,
            "latitude": location.latitude,
            "longitude": location.longitude,
            "recorded_at": recorded_at
        }

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not save ambulance location"
        )


@app.get("/ambulances/{ambulance_id}/location")
def get_location(
    ambulance_id: str = Path(
        min_length=1,
        max_length=50,
        pattern=r"^[A-Za-z0-9_-]+$"
    ),
    db: Session = Depends(get_db)
):
    result = db.execute(
        text("""
            SELECT ambulance_id, latitude, longitude, recorded_at
            FROM ambulance_locations
            WHERE ambulance_id = :ambulance_id
            ORDER BY recorded_at DESC, id DESC
            LIMIT 1
        """),
        {"ambulance_id": ambulance_id}
    ).mappings().first()

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Ambulance location not found"
        )

    return dict(result)
