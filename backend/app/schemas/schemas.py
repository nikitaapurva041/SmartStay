
from typing import Literal
from datetime import date, datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict


BusinessType = Literal["HOTEL", "RESORT", "HOMESTAY", "PG"]
PropertyType = Literal["HOTEL", "RESORT", "HOMESTAY", "PG"]


class OrganizationRegister(BaseModel):
    organization_name: str = Field(min_length=2, max_length=150)
    business_type: BusinessType
    organization_email: EmailStr
    owner_name: str = Field(min_length=2, max_length=150)
    owner_email: EmailStr
    password: str = Field(min_length=12, max_length=128)


class OrganizationResponse(BaseModel):
    id: str
    name: str
    slug: str
    business_type: str
    email: str

    model_config = ConfigDict(from_attributes=True)


class UserResponse(BaseModel):
    id: str
    full_name: str
    email: str
    role: str

    model_config = ConfigDict(from_attributes=True)


class RegistrationResponse(BaseModel):
    message: str
    organization: OrganizationResponse
    owner: UserResponse
    
class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class PropertyCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    code: str = Field(min_length=2, max_length=50)
    property_type: PropertyType
    address: str = Field(min_length=5, max_length=500)
    city: str
    state: str
    country: str = "India"


class PropertyResponse(BaseModel):
    id: str
    organization_id: str
    name: str
    code: str
    property_type: str
    address: str
    city: str
    state: str
    country: str

    model_config = {"from_attributes": True}
    
RoomStatus = Literal[
    "AVAILABLE",
    "OCCUPIED",
    "CLEANING",
    "MAINTENANCE"
]


class RoomCreate(BaseModel):
    property_id: str
    room_number: str = Field(min_length=1, max_length=20)
    room_type: str = Field(min_length=2, max_length=50)
    capacity: int = Field(ge=1)
    price_per_night: float = Field(gt=0)


class RoomUpdate(BaseModel):
    room_number: str = Field(min_length=1, max_length=20)
    room_type: str = Field(min_length=2, max_length=50)
    capacity: int = Field(ge=1)
    price_per_night: float = Field(gt=0)


class RoomStatusUpdate(BaseModel):
    status: RoomStatus


class RoomResponse(BaseModel):
    id: str
    property_id: str
    room_number: str
    room_type: str
    capacity: int
    price_per_night: float
    status: str

    model_config = ConfigDict(from_attributes=True)


# Booking Schemas

class GuestCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr | None = None
    phone: str = Field(min_length=10, max_length=20)


class GuestResponse(BaseModel):
    id: str
    organization_id: str
    full_name: str
    email: str | None
    phone: str
    created_at: datetime

    model_config = {"from_attributes": True}


# Booking Management Schemas

BookingStatus = Literal[
    "PENDING",
    "CONFIRMED",
    "CHECKED_IN",
    "CHECKED_OUT",
    "CANCELLED"
]


class BookingCreate(BaseModel):
    property_id: str
    room_id: str
    guest_id: str

    check_in: date
    check_out: date

    number_of_guests: int = Field(ge=1)


class BookingStatusUpdate(BaseModel):
    status: BookingStatus



class BookingResponse(BaseModel):
    id: str
    booking_reference: str
    organization_id: str
    property_id: str
    room_id: str
    guest_id: str
    check_in: date
    check_out: date
    actual_check_in: datetime | None = None
    actual_check_out: datetime | None = None
    number_of_guests: int
    total_amount: float
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

