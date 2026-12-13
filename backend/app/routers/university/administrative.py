from fastapi import APIRouter, Body, Depends, Request
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.controller.university import administrative as controller

router = APIRouter(prefix="/administrative", tags=["Administrative"])

SAMPLE_BODY = {
    "class_code": "66CNTT6",
    "class_name": "Công nghệ thông tin 6 - K66",
    "description": "Lớp hành chính ngành CNTT khóa 66",
    "lecturer_id": None,
    "major_id": 1,
    "status": "active",
}


@router.get("/")
def list_administratives(request: Request, db: Session = Depends(get_db)):
    return controller.get_all(request, db)


@router.get("/{class_id}")
def get_administrative(class_id: int, db: Session = Depends(get_db)):
    return controller.get_administrative(class_id, db)


@router.post("/", status_code=201)
async def create_administrative(
    request: Request,
    db: Session = Depends(get_db),
    body: dict = Body(default=SAMPLE_BODY),
):
    return await controller.create_administrative(request, db)


@router.patch("/{class_id}")
async def patch_administrative(
    class_id: int,
    request: Request,
    db: Session = Depends(get_db),
    body: dict = Body(default=SAMPLE_BODY),
):
    return await controller.patch_administrative(class_id, request, db)


@router.delete("/{class_id}")
def delete_administrative(class_id: int, db: Session = Depends(get_db)):
    return controller.delete_administrative(class_id, db)