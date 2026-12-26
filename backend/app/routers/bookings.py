
from datetime import date, datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_

from backend.app.database import get_db
from backend.app.models import Booking, Guest, Property, Room
from backend.app.schemas.schemas import (
    BookingCreate,
    BookingResponse,
    BookingStatusUpdate
)
from backend.app.core.dependencies import get_current_user


router = APIRouter()


# Check room availability
@router.get("/availability")
def check_room_availability(
    property_id: str,
    check_in: date,
    check_out: date,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    if check_out <= check_in:
        raise HTTPException(
            status_code=400,
            detail="Check-out date must be after check-in date"
        )

    property_obj = db.query(Property).filter(
        Property.id == property_id,
        Property.organization_id == current_user.organization_id
    ).first()

    if not property_obj:
        raise HTTPException(status_code=404, detail="Property not found")

    rooms = db.query(Room).filter(
        Room.property_id == property_id,
        Room.status == "AVAILABLE"
    ).all()

    available_rooms = []

    for room in rooms:
        overlapping_booking = db.query(Booking).filter(
            Booking.room_id == room.id,
            Booking.organization_id == current_user.organization_id,
            Booking.status.in_(["PENDING", "CONFIRMED", "CHECKED_IN"]),
            Booking.check_in < check_out,
            Booking.check_out > check_in
        ).first()

        if not overlapping_booking:
            available_rooms.append({
                "room_id": room.id,
                "room_number": room.room_number,
                "room_type": room.room_type,
                "capacity": room.capacity,
                "price_per_night": float(room.price_per_night)
            })

    return {
        "property_id": property_id,
        "check_in": check_in,
        "check_out": check_out,
        "available_rooms": available_rooms
    }


# Create a booking
@router.post(
    "/",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED
)
def create_booking(
    booking_data: BookingCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    if not current_user.organization_id:
        raise HTTPException(status_code=403, detail="Organization not found")

    if booking_data.check_out <= booking_data.check_in:
        raise HTTPException(
            status_code=400,
            detail="Check-out date must be after check-in date"
        )

    property_obj = db.query(Property).filter(
        Property.id == booking_data.property_id,
        Property.organization_id == current_user.organization_id
    ).first()

    if not property_obj:
        raise HTTPException(status_code=404, detail="Property not found")

    room = db.query(Room).filter(
        Room.id == booking_data.room_id,
        Room.property_id == property_obj.id
    ).first()

    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    if room.status != "AVAILABLE":
        raise HTTPException(
            status_code=400,
            detail=f"Room is currently {room.status}"
        )

    guest = db.query(Guest).filter(
        Guest.id == booking_data.guest_id,
        Guest.organization_id == current_user.organization_id
    ).first()

    if not guest:
        raise HTTPException(status_code=404, detail="Guest not found")

    if booking_data.number_of_guests > room.capacity:
        raise HTTPException(
            status_code=400,
            detail=f"Room capacity is {room.capacity} guests"
        )

    overlapping_booking = db.query(Booking).filter(
        Booking.room_id == room.id,
        Booking.organization_id == current_user.organization_id,
        Booking.status.in_(["PENDING", "CONFIRMED", "CHECKED_IN"]),
        Booking.check_in < booking_data.check_out,
        Booking.check_out > booking_data.check_in
    ).first()

    if overlapping_booking:
        raise HTTPException(
            status_code=409,
            detail="Room is already booked for these dates"
        )

    nights = (booking_data.check_out - booking_data.check_in).days
    total_amount = nights * float(room.price_per_night)

    new_booking = Booking(
        organization_id=current_user.organization_id,
        property_id=property_obj.id,
        room_id=room.id,
        guest_id=guest.id,
        check_in=booking_data.check_in,
        check_out=booking_data.check_out,
        number_of_guests=booking_data.number_of_guests,
        total_amount=total_amount,
        status="CONFIRMED"
    )

    try:
        db.add(new_booking)
        db.commit()
        db.refresh(new_booking)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not create booking"
        )

    return new_booking


# Get all bookings
@router.get("/", response_model=list[BookingResponse])
def get_bookings(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    bookings = db.query(Booking).filter(
        Booking.organization_id == current_user.organization_id
    ).all()

    return bookings


# Get one booking
@router.get("/{booking_id}", response_model=BookingResponse)
def get_booking(
    booking_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.organization_id == current_user.organization_id
    ).first()

    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    return booking


# Update booking status

# Update booking status with automatic check-in/check-out
@router.patch("/{booking_id}/status", response_model=BookingResponse)
def update_booking_status(
    booking_id: str,
    status_data: BookingStatusUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.organization_id == current_user.organization_id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    allowed_transitions = {
        "PENDING": ["CONFIRMED", "CANCELLED"],
        "CONFIRMED": ["CHECKED_IN", "CANCELLED"],
        "CHECKED_IN": ["CHECKED_OUT"],
        "CHECKED_OUT": [],
        "CANCELLED": []
    }

    new_status = status_data.status

    if new_status not in allowed_transitions.get(booking.status, []):
        raise HTTPException(
            status_code=400,
            detail=f"Cannot change booking from {booking.status} to {new_status}"
        )

    room = db.query(Room).filter(
        Room.id == booking.room_id,
        Room.property_id == booking.property_id
    ).first()

    if not room:
        raise HTTPException(
            status_code=404,
            detail="Associated room not found"
        )

    try:
        if new_status == "CHECKED_IN":

            if room.status != "AVAILABLE":
                raise HTTPException(
                    status_code=400,
                    detail=f"Room is currently {room.status}"
                )

            booking.actual_check_in = datetime.now(timezone.utc)
            room.status = "OCCUPIED"

        elif new_status == "CHECKED_OUT":

            booking.actual_check_out = datetime.now(timezone.utc)
            room.status = "CLEANING"

        booking.status = new_status

        db.commit()
        db.refresh(booking)

    except Exception:
        db.rollback()
        raise

    return booking
