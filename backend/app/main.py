
from fastapi import FastAPI

from backend.app.routers import auth
from backend.app.routers import properties
from backend.app.routers import rooms
from backend.app.routers import guests
from backend.app.routers import bookings

app = FastAPI(
    title="SmartStay API",
    description="Hospitality Management SaaS Platform",
    version="1.0.0",
)

app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(properties.router, prefix="/properties", tags=["Properties"])
app.include_router(rooms.router, prefix="/rooms", tags=["Rooms"])
app.include_router(guests.router, prefix="/guests", tags=["Guest Management"])
app.include_router(bookings.router, prefix="/bookings", tags=["Booking Management"])


@app.get("/")
def root():
    return {"message": "Welcome to SmartStay API"}


@app.get("/health")
def health():
    return {"status": "healthy"}
