
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.database import get_db
from backend.app.models import Room, Property
from backend.app.core.dependencies import get_current_user
from backend.app.schemas.schemas import (
    RoomCreate,
    RoomUpdate,
    RoomStatusUpdate,
    RoomResponse
)

router = APIRouter()


# Helper: Check property belongs to logged-in organization
def get_organization_property(property_id, current_user, db):
    if not current_user.organization_id:
        raise HTTPException(status_code=403, detail="Organization access required")

    property_obj = db.query(Property).filter(
        Property.id == property_id,
        Property.organization_id == current_user.organization_id
    ).first()

    if not property_obj:
        raise HTTPException(status_code=404, detail="Property not found")

    return property_obj


# 1. Add Room
@router.post("/", response_model=RoomResponse, status_code=201)
def create_room(
    room_data: RoomCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    get_organization_property(room_data.property_id, current_user, db)

    room = Room(
        property_id=room_data.property_id,
        room_number=room_data.room_number,
        room_type=room_data.room_type,
        capacity=room_data.capacity,
        price_per_night=room_data.price_per_night,
        status="AVAILABLE"
    )

    db.add(room)

    try:
        db.commit()
        db.refresh(room)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Room number already exists in this property"
        )

    return room


# 2. View all rooms
@router.get("/", response_model=list[RoomResponse])
def get_rooms(
    property_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    get_organization_property(property_id, current_user, db)

    return (
        db.query(Room)
        .join(Property, Room.property_id == Property.id)
        .filter(Property.organization_id == current_user.organization_id)
        .filter(Room.property_id == property_id)
        .order_by(Room.room_number)
        .all()
    )


# 3. View single room
@router.get("/{room_id}", response_model=RoomResponse)
def get_room(
    room_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    room = (
        db.query(Room)
        .join(Property, Room.property_id == Property.id)
        .filter(
            Room.id == room_id,
            Property.organization_id == current_user.organization_id
        )
        .first()
    )

    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    return room


# 4. Update room details
@router.put("/{room_id}", response_model=RoomResponse)
def update_room(
    room_id: str,
    room_data: RoomUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    room = (
        db.query(Room)
        .join(Property, Room.property_id == Property.id)
        .filter(
            Room.id == room_id,
            Property.organization_id == current_user.organization_id
        )
        .first()
    )

    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    room.room_number = room_data.room_number
    room.room_type = room_data.room_type
    room.capacity = room_data.capacity
    room.price_per_night = room_data.price_per_night

    try:
        db.commit()
        db.refresh(room)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Room number already exists in this property"
        )

    return room


# 5. Update room status
@router.patch("/{room_id}/status", response_model=RoomResponse)
def update_room_status(
    room_id: str,
    status_data: RoomStatusUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    room = (
        db.query(Room)
        .join(Property, Room.property_id == Property.id)
        .filter(
            Room.id == room_id,
            Property.organization_id == current_user.organization_id
        )
        .first()
    )

    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    room.status = status_data.status

    db.commit()
    db.refresh(room)

    return room


# Complete housekeeping after room cleaning
@router.patch("/{room_id}/housekeeping")
def complete_housekeeping(
    room_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    room = db.query(Room).join(Property).filter(
        Room.id == room_id,
        Property.organization_id == current_user.organization_id
    ).first()

    if not room:
        raise HTTPException(
            status_code=404,
            detail="Room not found"
        )

    if room.status != "CLEANING":
        raise HTTPException(
            status_code=400,
            detail=f"Room cannot be marked as clean. Current status: {room.status}"
        )

    room.status = "AVAILABLE"

    db.commit()
    db.refresh(room)

    return {
        "message": "Housekeeping completed successfully",
        "room_id": room.id,
        "room_number": room.room_number,
        "status": room.status
    }
