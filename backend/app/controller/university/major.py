from datetime import datetime
import math
from fastapi import HTTPException, Request
from sqlalchemy import and_, collate, or_
from sqlalchemy.orm import Session

from app.models.faculty import Faculty
from app.models.major import Major

LIMIT_ITEM = 10
COLLATION = "utf8mb4_0900_ai_ci"


def _error(status_code: int, title: str, message: str):
    return HTTPException(
        status_code=status_code,
        detail={"title": title, "message": message},
    )


def _serialize_major(major: Major, faculty_name: str = None):
    return {
        "id": major.id,
        "major_code": major.major_code,
        "major_name": major.major_name,
        "faculty_id": major.faculty_id,
        "faculty_name": faculty_name,
        "description": major.description,
        "degree_level": major.degree_level,
        "duration": major.duration,
        "status": major.status,
        "created_at": major.created_at,
        "updated_at": major.updated_at,
    }


def _validate_major_data(data: dict):
    major_code = (data.get("major_code") or "").strip()
    major_name = (data.get("major_name") or "").strip()
    description = (data.get("description") or "").strip()
    status = (data.get("status") or "active").strip()
    degree_level = (data.get("degree_level") or "Đại học").strip()
    faculty_id = data.get("faculty_id")
    duration = data.get("duration", 4)

    if not major_code or not major_name:
        raise _error(
            400,
            "Dữ liệu không hợp lệ!",
            "Mã ngành và tên ngành không được để trống.",
        )

    if len(major_code) > 20 or len(major_name) > 150:
        raise _error(
            400,
            "Dữ liệu không hợp lệ!",
            "Mã ngành tối đa 20 ký tự và tên ngành tối đa 150 ký tự.",
        )

    if status not in ["active", "inactive"]:
        raise _error(
            400,
            "Trạng thái không hợp lệ!",
            "Trạng thái chỉ được là active hoặc inactive.",
        )

    if not degree_level or len(degree_level) > 50:
        raise _error(
            400,
            "Dữ liệu không hợp lệ!",
            "Trình độ đào tạo không hợp lệ.",
        )

    try:
        faculty_id = int(faculty_id)
        duration = int(duration)
    except (TypeError, ValueError):
        raise _error(
            400,
            "Dữ liệu không hợp lệ!",
            "Khoa quản lý và thời gian đào tạo phải có kiểu dữ liệu hợp lệ.",
        )

    if duration <= 0:
        raise _error(
            400,
            "Dữ liệu không hợp lệ!",
            "Thời gian đào tạo phải là số nguyên dương.",
        )

    return {
        "major_code": major_code,
        "major_name": major_name,
        "description": description,
        "status": status,
        "degree_level": degree_level,
        "faculty_id": faculty_id,
        "duration": duration,
    }


def _check_faculty_exists(db: Session, faculty_id: int):
    faculty = (
        db.query(Faculty)
        .filter(
            and_(
                Faculty.id == faculty_id,
                Faculty.deleted == False,
            )
        )
        .first()
    )

    if faculty is None:
        raise _error(
            404,
            "Khoa không tồn tại!",
            "Khoa được chọn không tồn tại hoặc đã bị xóa.",
        )
    return faculty


def _check_duplicate(
    db: Session, major_code: str, major_name: str, exclude_id: int = None
):
    conditions = [
        Major.deleted == False,
        or_(
            Major.major_code == major_code,
            Major.major_name == major_name,
        ),
    ]
    if exclude_id is not None:
        conditions.append(Major.id != exclude_id)

    check = db.query(Major).filter(and_(*conditions)).first()

    if check is not None:
        raise _error(
            409,
            "Ngành đã tồn tại!",
            "Mã ngành hoặc tên ngành đã được sử dụng trong hệ thống. Vui lòng kiểm tra lại.",
        )


def get_all(request: Request, db: Session):
    try:
        try:
            page = int(request.query_params.get("page") or 1)
        except ValueError:
            page = 1
        status = request.query_params.get("status")
        keyword = (request.query_params.get("keyword") or "").strip()
        faculty_filter = request.query_params.get("faculty_id", "")

        if page < 1:
            page = 1

        base_query = (
            db.query(Major, Faculty.faculty_name)
            .join(Faculty, Major.faculty_id == Faculty.id)
            .filter(
                Major.deleted == False,
                Faculty.deleted == False,
            )
        )

        cntRows = base_query.count()
        cntActive = base_query.filter(Major.status == "active").count()
        cntInActive = base_query.filter(Major.status == "inactive").count()

        query = base_query

        if status and status != "all":
            query = query.filter(Major.status == status)

        if faculty_filter and faculty_filter != "all":
            try:
                query = query.filter(Major.faculty_id == int(faculty_filter))
            except ValueError:
                raise _error(
                    400,
                    "Dữ liệu không hợp lệ!",
                    "Mã khoa dùng để lọc không hợp lệ.",
                )

        if keyword:
            search = f"%{keyword}%"
            query = query.filter(
                or_(
                    collate(Major.major_code, COLLATION).like(search),
                    collate(Major.major_name, COLLATION).like(search),
                    collate(Faculty.faculty_name, COLLATION).like(search),
                )
            )

        cntFiltered = query.count()
        totalPage = math.ceil(cntFiltered / LIMIT_ITEM) if cntFiltered > 0 else 1

        majors = (
            query.order_by(Major.id.asc())
            .offset((page - 1) * LIMIT_ITEM)
            .limit(LIMIT_ITEM)
            .all()
        )

        result = [
            _serialize_major(major, faculty_name) for major, faculty_name in majors
        ]

        return {
            "success": True,
            "currentPage": page,
            "totalPage": totalPage,
            "majors": result,
            "overview": {
                "total": cntRows,
                "cntActive": cntActive,
                "cntInActive": cntInActive,
            },
        }

    except HTTPException:
        raise
    except Exception as e:
        print("LỖI GET ALL MAJOR:", repr(e))
        raise _error(400, "Có lỗi xảy ra!", "Không thể lấy dữ liệu Ngành")


async def create_major(request: Request, db: Session):
    try:
        data = await request.json()
        clean = _validate_major_data(data)

        _check_duplicate(db, clean["major_code"], clean["major_name"])
        _check_faculty_exists(db, clean["faculty_id"])

        major = Major(**clean)
        db.add(major)
        db.commit()
        db.refresh(major)

        return {
            "success": True,
            "title": "Tạo ngành thành công!",
            "message": "Ngành mới đã được thêm vào hệ thống. Bạn có thể tiếp tục quản lý thông tin ngành tại danh sách ngành.",
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print("LỖI CREATE MAJOR:", repr(e))
        raise _error(
            500, "Có lỗi xảy ra!", "Không thể tạo ngành. Vui lòng thử lại sau."
        )


def delete_major(major_id: int, db: Session):
    try:
        detailMajor = (
            db.query(Major)
            .filter(
                Major.id == major_id,
                Major.deleted == False,
            )
            .first()
        )

        if detailMajor is None:
            raise _error(
                404,
                "Ngành không tồn tại!",
                f"Không tìm thấy ngành có mã là: {major_id}",
            )

        detailMajor.deleted = True
        detailMajor.deleted_at = datetime.now()

        db.commit()
        db.refresh(detailMajor)

        return {
            "success": True,
            "title": "Xoá ngành thành công",
            "message": "Ngành đã được chuyển vào danh sách đã xóa. Bạn có thể khôi phục ngành này bất cứ lúc nào nếu cần.",
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print("LỖI DELETE MAJOR:", repr(e))
        raise _error(
            500, "Có lỗi xảy ra!", "Không thể xoá ngành. Vui lòng thử lại sau."
        )


def get_major(major_id: int, db: Session):
    try:
        row = (
            db.query(Major, Faculty.faculty_name)
            .join(Faculty, Major.faculty_id == Faculty.id)
            .filter(
                Major.id == major_id,
                Major.deleted == False,
            )
            .first()
        )

        if row is None:
            raise _error(
                404,
                "Ngành không tồn tại!",
                f"Không tìm thấy ngành có mã là: {major_id}",
            )

        major, faculty_name = row

        return {
            "success": True,
            "detail": _serialize_major(major, faculty_name),
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print("LỖI DETAIL MAJOR:", repr(e))
        raise _error(
            500,
            "Có lỗi xảy ra!",
            "Không thể lấy chi tiết ngành. Vui lòng thử lại sau.",
        )


async def patch_major(major_id: int, request: Request, db: Session):
    try:
        data = await request.json()
        clean = _validate_major_data(data)

        major = (
            db.query(Major)
            .filter(
                and_(
                    Major.id == major_id,
                    Major.deleted == False,
                )
            )
            .first()
        )

        if major is None:
            raise _error(
                404,
                "Ngành không tồn tại!",
                f"Không tồn tại ngành có mã ID là {major_id}. Vui lòng kiểm tra lại.",
            )

        _check_duplicate(
            db, clean["major_code"], clean["major_name"], exclude_id=major_id
        )
        _check_faculty_exists(db, clean["faculty_id"])

        major.major_code = clean["major_code"]
        major.major_name = clean["major_name"]
        major.description = clean["description"]
        major.faculty_id = clean["faculty_id"]
        major.degree_level = clean["degree_level"]
        major.duration = clean["duration"]
        major.status = clean["status"]

        db.commit()
        db.refresh(major)

        return {
            "success": True,
            "title": "Cập nhật ngành thành công!",
            "message": "Thông tin ngành đã được cập nhật thành công.",
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print("LỖI UPDATE MAJOR:", repr(e))
        raise _error(
            500,
            "Có lỗi xảy ra!",
            "Không thể cập nhật thông tin ngành. Vui lòng thử lại sau.",
        )