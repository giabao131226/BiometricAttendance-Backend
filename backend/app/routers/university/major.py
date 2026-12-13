from fastapi import APIRouter, Body, Depends, Request
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.controller.university import major as controller

router = APIRouter(prefix="/majors", tags=["Major"])

MAJOR_SAMPLE = {
    "major_code": "CNTT",
    "major_name": "Công nghệ thông tin",
    "description": "Ngành Công nghệ thông tin",
    "status": "active",
}


@router.get("/")
def list_majors(request: Request, db: Session = Depends(get_db)):
    return controller.get_all(request, db)


@router.get("/{major_id}")
def get_major(major_id: int, db: Session = Depends(get_db)):
    return controller.get_major(major_id, db)


@router.post("/", status_code=201)
async def create_major(
    request: Request,
    db: Session = Depends(get_db),
    body: dict = Body(default=MAJOR_SAMPLE),
):
    return await controller.create_major(request, db)


@router.patch("/{major_id}")
async def patch_major(
    major_id: int,
    request: Request,
    db: Session = Depends(get_db),
    body: dict = Body(default=MAJOR_SAMPLE),
):
    return await controller.patch_major(major_id, request, db)


@router.delete("/{major_id}")
def delete_major(major_id: int, db: Session = Depends(get_db)):
    return controller.delete_major(major_id, db)