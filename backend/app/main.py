from fastapi import FastAPI


from backend.app.routers import auth
from backend.app.routers import properties
from backend.app.routers import rooms

app = FastAPI(
    title="SmartStay API",
    description="Hospitality Management SaaS Platform",
    version="1.0.0",
)

app.include_router(auth.router, prefix="/auth", tags=["Authentication"])

@app.get("/")
def root():
     return {"message": "Welcome to SmartStay API"}


@app.get("/health")
def health():
    return {"status": "healthy"}

app.include_router(properties.router, prefix="/properties", tags=["Properties"])
app.include_router(rooms.router, prefix="/rooms", tags=["Rooms"])