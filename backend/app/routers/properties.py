
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models import Property, User
from backend.app.schemas.schemas import PropertyCreate, PropertyResponse
from backend.app.core.dependencies import get_current_user

router = APIRouter()


@router.post("/", response_model=PropertyResponse, status_code=201)
def create_property(
    data: PropertyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "ORG_OWNER":
        raise HTTPException(
            status_code=403,
            detail="Only organization owners can create properties"
        )

    if not current_user.organization_id:
        raise HTTPException(
            status_code=403,
            detail="User is not associated with an organization"
        )

    existing = db.query(Property).filter(
        Property.organization_id == current_user.organization_id,
        Property.code == data.code
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Property code already exists in your organization"
        )

    property_obj = Property(
        organization_id=current_user.organization_id,
        **data.model_dump()
    )

    db.add(property_obj)
    db.commit()
    db.refresh(property_obj)

    return property_obj


@router.get("/", response_model=list[PropertyResponse])
def list_properties(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not current_user.organization_id:
        raise HTTPException(
            status_code=403,
            detail="User is not associated with an organization"
        )

    return db.query(Property).filter(
        Property.organization_id == current_user.organization_id
    ).all()
