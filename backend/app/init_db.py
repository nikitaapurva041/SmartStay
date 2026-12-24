from backend.app.database import Base, engine
from backend.app.models import (
    Organization,
    User,
    Property,
    Room,
    Guest,
    Booking
)

print("Creating SmartStay database tables...")

Base.metadata.create_all(bind=engine)

print("SmartStay database tables created successfully!")