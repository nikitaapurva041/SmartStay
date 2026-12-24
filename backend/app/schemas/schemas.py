
from typing import Literal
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
