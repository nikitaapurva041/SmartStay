
import re
import uuid
from backend.app.schemas.schemas import LoginRequest, TokenResponse
from backend.app.core.dependencies import get_current_user
from backend.app.core.security import verify_password, create_access_token
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models import Organization, User
from backend.app.schemas.schemas import (
    OrganizationRegister,
    RegistrationResponse,
)
from backend.app.core.security import hash_password

router = APIRouter()


@router.post(
    "/register-organization",
    response_model=RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_organization(
    data: OrganizationRegister,
    db: Session = Depends(get_db),
):
    # Check existing emails
    if db.query(User).filter(User.email == data.owner_email).first():
        raise HTTPException(status_code=409, detail="Owner email already registered")

    if db.query(Organization).filter(
        Organization.email == data.organization_email
    ).first():
        raise HTTPException(status_code=409, detail="Organization email already registered")

    # Generate unique organization slug
    slug_base = re.sub(
        r"[^a-z0-9]+", "-", data.organization_name.lower()
    ).strip("-")

    slug = f"{slug_base}-{uuid.uuid4().hex[:6]}"

    # Create organization
    organization = Organization(
        name=data.organization_name,
        slug=slug,
        business_type=data.business_type,
        email=data.organization_email,
    )

    db.add(organization)
    db.flush()

    # Create owner account
    owner = User(
        organization_id=organization.id,
        full_name=data.owner_name,
        email=data.owner_email,
        password_hash=hash_password(data.password),
        role="ORG_OWNER",
    )

    db.add(owner)

    try:
        db.commit()
        db.refresh(organization)
        db.refresh(owner)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Registration failed")

    return {
        "message": "Organization registered successfully",
        "organization": organization,
        "owner": owner,
    }

@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):

    user = db.query(User).filter(
        User.email == data.email
    ).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Account is inactive"
        )

    if user.organization_id:
        organization = db.query(Organization).filter(
            Organization.id == user.organization_id
        ).first()

        if not organization or organization.status != "ACTIVE":
            raise HTTPException(
                status_code=403,
                detail="Organization is inactive"
            )

    token = create_access_token(user)

    return {
        "access_token": token,
        "token_type": "bearer"
    }


@router.get("/me")
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return {
        "message": "Authentication successful",
        "user_id": current_user.id,
        "name": current_user.full_name,
        "email": current_user.email,
        "role": current_user.role,
        "organization_id": current_user.organization_id
    }
