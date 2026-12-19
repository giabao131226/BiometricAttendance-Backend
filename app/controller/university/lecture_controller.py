from fastapi import HTTPException,Request
from app.database.database import engine, Base, get_db
from sqlalchemy.orm import Session
from app.models.account import Account
from app.models.lecture import Lecture
from app.models.department import Department
from app.models.faculty import Faculty
from sqlalchemy import and_,or_,collate
from datetime import datetime
from app.core.security import *
import math

def get_all_account_lecture(request,db):
    try:
        page = int(request.query_params.get("page") or 1)
        status = request.query_params.get("status","")
        keyword = request.query_params.get("keyword", "")
        department_id = request.query_params.get("department_id")
        faculty_id = request.query_params.get("faculty_id")

        if page < 1:
            page = 1

        pagination = {
            "limitItem": 10,
        }

        query = db.query(Account.status,Account.deleted,Department.faculty_id,Faculty.faculty_name,Lecture).join(
            Department,
            Department.id == Lecture.department_id
        ).join(
            Account,
            Account.id == Lecture.account_id
        ).join(
            Faculty,
            Faculty.id == Department.faculty_id
        ).filter(
            Account.deleted == False
        )

        cntRows = query.count()
        cntActive = query.filter(
            Account.status == "active",
        ).count()
        cntInActive = query.filter(
            Account.status == "inactive",
        ).count()

        if status is not None and status != "all" and status != "":
            query = query.filter(
                Account.status == status
            )

        if faculty_id is not None and faculty_id != "" and faculty_id != "all":
            query = query.filter(
                Department.faculty_id == faculty_id
            )

        if department_id is not None and department_id != "" and department_id != "all":
            query = query.filter(
                Lecture.department_id == department_id
            )

        if keyword is not None:
            search = f"%{keyword}%"

            query = query.filter(
                or_(
                    collate(Lecture.lecture_code, "utf8mb4_0900_ai_ci").like(search),
                    collate(Lecture.name, "utf8mb4_0900_ai_ci").like(search),
                    collate(Lecture.email,"utf8mb4_0900_ai_ci").like(search)
                )
            )
        cntLecture = query.count()

        totalPage = math.ceil(cntLecture / pagination["limitItem"])

        lectures = query.order_by(
            Lecture.lecture_id.asc()
        ).offset(
            (page - 1) * pagination["limitItem"]
        ).limit(
            pagination["limitItem"]
        ).all()
        data = []
        for status,deleted,faculty_id,faculty_name,lecture_data in lectures:
            data.append({
                "id": lecture_data.lecture_id,
                "name": lecture_data.name,
                "lecture_code": lecture_data.lecture_code,
                "phone": lecture_data.phone,
                "email": lecture_data.email,
                "date_of_birth": lecture_data.date_of_birth,
                "gender": lecture_data.gender,
                "degree": lecture_data.degree,
                "faculty_name": faculty_name,
                "status": status,
                "account_id": lecture_data.account_id
            })

        return page, totalPage, data,{
            "total": cntRows,
            "cntActive": cntActive,
            "cntInActive": cntInActive
        }

    except Exception as e:
        print(str(e))
        raise HTTPException(
            status_code=400,
            detail={
                "title": "Có lỗi xảy ra!",
                "message": "Không thể lấy dữ liệu Giảng Viên"
            }
        )

async def create_lecture(request: Request, db: Session):
    try:
        data = await request.json()
        department_id = int(data["department_id"])

        check = db.query(Account.deleted,Lecture).join(
            Account,
            Account.id == Lecture.account_id
        ).filter(
            Account.deleted == False,
            Lecture.lecture_code == data["lecture_code"]
        ).first()

        if check is not None:
            print("Chạy vào đây")
            raise HTTPException(
                status_code=409,
                detail={
                    "title": "Không Thể Thêm Mới Giảng Viên!",
                    "message": "Mã Giảng Viên đã được sử dụng trong hệ thống. Vui lòng kiểm tra lại."
                }
            )

        detailDepartment = db.query(Department).filter(
            Department.id == department_id,
            Department.deleted == False
        ).first()

        if detailDepartment is None:
            raise HTTPException(
                status_code=404,
                detail={
                    "title": "Không tìm thấy bộ môn!",
                    "message": "Không tìm thấy bộ môn hoặc bộ môn đã bị xóa."
                }
            )

        print(data["password"])
        hash_p = hash_password(data["password"])
        print(hash_password)
        if hash_password is None:
            return HTTPException(
                status_code=409,
                detail={
                    "title": "Không Thể Thêm Mới Giảng Viên",
                    "message": "Mật Khẩu không thể mã hoá. Vui lòng kiểm tra lại"
                }
            )
        account = Account(
            password = hash_p,
            role = "teacher",
            status = "active"    
        )
        db.add(account)
        db.flush()

        lecture = Lecture(
            lecture_code=data["lecture_code"],
            name=data["name"],
            phone=data.get("phone"),
            email=data["email"],
            department_id=int(data["department_id"]),
            date_of_birth=data["date_of_birth"],
            gender=data["gender"],
            degree=data["degree"],
            account_id = account.id
        )

        db.add(lecture)
        db.commit()
        db.refresh(account)
        db.refresh(lecture)

        return {
            "success": True,
            "title": "Thêm Mới Giảng Viên Thành Công",
            "message": "Thông tin Giảng Viên mới đã được thêm vào hệ thống."
        }

    except HTTPException:
        raise

    except Exception as e:
        db.rollback()
        print(repr(e))
        raise HTTPException(
            status_code=500,
            detail={
                "title": "Có lỗi xảy ra!",
                "message": "Không thể thêm mới Giảng Viên. Vui lòng thử lại sau."
            }
        )

def delete_lecture(account_id,db: Session):
    try:
        account_id = int(account_id)
        print("ID Tài Khoản",account_id)
        detailAccount = db.query(Account).filter(
            Account.id == account_id,
            Account.deleted == False
        ).first()

        print("thông tin tài khoản: ",detailAccount)

        if(detailAccount is None):
            raise HTTPException(
                status_code=404,
                detail= "Không tìm thấy Giảng Viên có mã là: "+ str(id)
            )

        detailAccount.deleted = True
        detailAccount.deleted_at = datetime.now()

        db.commit()
        db.refresh(detailAccount)

        return {
            "success": True,
            "title": "Xoá Giảng Viên thành công!",
            "message": "Giảng Viên đã được chuyển vào danh sách đã xóa. Bạn có thể khôi phục ngành này bất cứ lúc nào nếu cần."
        }
    except HTTPException:
            raise
    
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail={
                "title": "Có lỗi xảy ra!",
                "message": "Không thể xoá Giảng Viên. Vui lòng thử lại sau."
            }
        )

def detail_lecture(account_id:int,db:Session):
    try:
        lecture_data = db.query(
            Lecture,
            Account.status.label("status")
        ).join(
            Account,
            Account.id == Lecture.account_id
        ).filter(
            Lecture.account_id == account_id,
            Account.deleted == False
        ).first()

        if lecture_data is None:
            raise HTTPException(
                status_code=404,
                detail="Không tìm thấy Giảng Viên có mã là: " + str(account_id)
            )

        lecture = lecture_data[0]

        detail = {
            "id": lecture.lecture_id,
            "name": lecture.name,
            "lecture_code": lecture.lecture_code,
            "phone": lecture.phone,
            "email": lecture.email,
            "date_of_birth": lecture.date_of_birth,
            "gender": lecture.gender,
            "degree": lecture.degree,
            "department_id": lecture.department_id,
            "status": lecture_data.status,
            "account_id": lecture.account_id
        }

        return {
            "success": True,
            "detail": detail
        }

    except HTTPException:
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail={
                "title": "Có lỗi xảy ra!",
                "message": "Không thể lấy thông tin Giảng Viên. Vui lòng thử lại sau."
            }
        )


async def edit_lecture(account_id: int, request: Request, db: Session):
    try:
        data = await request.json()

        lecture_code = data.get("lecture_code")
        name = data.get("name")
        phone = data.get("phone")
        email = data.get("email")
        department_id = data.get("department_id")
        date_of_birth = data.get("date_of_birth")
        gender = data.get("gender")
        degree = data.get("degree")
        status = data.get("status")

        lecture_data = db.query(Lecture, Account).join(
            Account,
            Account.id == Lecture.account_id
        ).filter(
            Lecture.account_id == account_id,
            Account.deleted == False
        ).first()

        if not lecture_data:
            raise HTTPException(
                status_code=404,
                detail={
                    "title": "Không tìm thấy giảng viên",
                    "message": "Giảng viên không tồn tại hoặc đã bị xóa."
                }
            )

        lecture, account = lecture_data

        department = db.query(Department).filter(
            Department.id == department_id,
            Department.deleted == False
        ).first()

        if not department:
            raise HTTPException(
                status_code=404,
                detail={
                    "title": "Không tìm thấy bộ môn",
                    "message": "Bộ môn không tồn tại hoặc đã bị xóa."
                }
            )

        if status not in ["active", "inactive"]:
            raise HTTPException(
                status_code=400,
                detail={
                    "title": "Trạng thái không hợp lệ",
                    "message": "Trạng thái chỉ được là active hoặc inactive."
                }
            )

        lecture.lecture_code = lecture_code
        lecture.name = name
        lecture.phone = phone
        lecture.email = email
        lecture.department_id = department_id
        lecture.date_of_birth = (
            datetime.strptime(date_of_birth, "%Y-%m-%d")
            if date_of_birth else None
        )
        lecture.gender = gender
        lecture.degree = degree

        account.status = status

        db.commit()
        db.refresh(lecture)
        db.refresh(account)

        return {
            "success": True,
            "title": "Cập nhật thành công",
            "message": "Thông tin giảng viên đã được cập nhật."
        }

    except HTTPException:
        raise

    except Exception as e:
        db.rollback()
        print("LỖI UPDATE LECTURE:", repr(e))
        raise HTTPException(
            status_code=500,
            detail={
                "title": "Lỗi hệ thống",
                "message": "Không thể cập nhật thông tin giảng viên."
            }
        )