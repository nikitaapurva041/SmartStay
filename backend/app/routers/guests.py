
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models import Guest
from backend.app.schemas.schemas import GuestCreate, GuestResponse
from backend.app.core.dependencies import get_current_user

router = APIRouter()


# Register a new guest
@router.post("/", response_model=GuestResponse, status_code=status.HTTP_201_CREATED)
def create_guest(
    guest_data: GuestCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    if not current_user.organization_id:
        raise HTTPException(
            status_code=403,
            detail="User is not associated with an organization"
        )

    new_guest = Guest(
        organization_id=current_user.organization_id,
        full_name=guest_data.full_name,
        email=guest_data.email,
        phone=guest_data.phone
    )

    db.add(new_guest)
    db.commit()
    db.refresh(new_guest)

    return new_guest


# Get all guests belonging to the logged-in organization
@router.get("/", response_model=list[GuestResponse])
def get_guests(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    if not current_user.organization_id:
        raise HTTPException(status_code=403, detail="Organization not found")

    guests = db.query(Guest).filter(
        Guest.organization_id == current_user.organization_id
    ).all()

    return guests


# Get one guest by ID
@router.get("/{guest_id}", response_model=GuestResponse)
def get_guest(
    guest_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    guest = db.query(Guest).filter(
        Guest.id == guest_id,
        Guest.organization_id == current_user.organization_id
    ).first()

    if not guest:
        raise HTTPException(
            status_code=404,
            detail="Guest not found"
        )

    return guest
