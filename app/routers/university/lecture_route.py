from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.controller.university import lecture_controller

router = APIRouter(prefix="/account/lecture",tags=["Lecture"])

@router.get("")
def get_all_account_lecture(request: Request,db:Session = Depends(get_db)):
    page, totalPage, data,overview = lecture_controller.get_all_account_lecture(request,db)
    return {
        "success": True,
        "lectures": data,
        "overview": overview,
        "currentPage": page,
        "totalPage": totalPage 
    }

@router.post("/create")
async def create_lecture(request: Request,db: Session = Depends(get_db)):
    return await lecture_controller.create_lecture(request,db)

@router.patch("/delete/{account_id}")
def delete_lecture(account_id: int,db: Session = Depends(get_db)):
    return lecture_controller.delete_lecture(account_id,db)

@router.get("/detail/{account_id}")
def detail_lecture(account_id:int,db:Session = Depends(get_db)):
    return lecture_controller.detail_lecture(account_id,db)

@router.patch("/edit/{account_id}")
async def edit_lecture(account_id: int,request: Request,db: Session = Depends(get_db)):
    return await lecture_controller.edit_lecture(account_id,request,db)