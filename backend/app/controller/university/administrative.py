from datetime import datetime
import math
from fastapi import HTTPException, Request
from sqlalchemy import and_, collate, or_
from sqlalchemy.orm import Session

from app.models.administrative import Administrative
from app.models.major import Major

LIMIT_ITEM = 10
COLLATION = "utf8mb4_0900_ai_ci"


def _error(status_code: int, title: str, message: str):
    return HTTPException(
        status_code=status_code,
        detail={"title": title, "message": message},
    )


def _serialize_administrative(admin_class: Administrative, major_name: str = None):
    return {
        "id": admin_class.id,
        "class_code": admin_class.class_code,
        "class_name": admin_class.class_name,
        "description": admin_class.description,
        "lecturer_id": admin_class.lecturer_id,
        "major_id": admin_class.major_id,
        "major_name": major_name,
        "status": admin_class.status,
        "created_at": admin_class.created_at,
        "updated_at": admin_class.updated_at,
    }


def _validate_administrative_data(data: dict):
    class_code = (data.get("class_code") or "").strip()
    class_name = (data.get("class_name") or "").strip()
    description = (data.get("description") or "").strip()
    status = (data.get("status") or "active").strip()
    major_id = data.get("major_id")
    raw_lecturer_id = data.get("lecturer_id")

    if not class_code or not class_name:
        raise _error(
            400,
            "Dữ liệu không hợp lệ!",
            "Mã lớp và tên lớp không được để trống.",
        )

    if len(class_code) > 20 or len(class_name) > 150:
        raise _error(
            400,
            "Dữ liệu không hợp lệ!",
            "Mã lớp tối đa 20 ký tự và tên lớp tối đa 150 ký tự.",
        )

    if status not in ["active", "inactive"]:
        raise _error(
            400,
            "Trạng thái không hợp lệ!",
            "Trạng thái chỉ được là active hoặc inactive.",
        )

    try:
        major_id = int(major_id)
    except (TypeError, ValueError):
        raise _error(
            400,
            "Dữ liệu không hợp lệ!",
            "Ngành quản lý phải có kiểu dữ liệu hợp lệ.",
        )

    if major_id <= 0:
        raise _error(
            400,
            "Dữ liệu không hợp lệ!",
            "Ngành quản lý không hợp lệ.",
        )

    lecturer_id = None
    if raw_lecturer_id is not None and str(raw_lecturer_id).strip() != "":
        try:
            lecturer_id = int(raw_lecturer_id)
        except (TypeError, ValueError):
            raise _error(
                400,
                "Dữ liệu không hợp lệ!",
                "Giảng viên cố vấn phải có kiểu dữ liệu hợp lệ.",
            )
        if lecturer_id <= 0:
            raise _error(
                400,
                "Dữ liệu không hợp lệ!",
                "Giảng viên cố vấn không hợp lệ.",
            )

    return {
        "class_code": class_code,
        "class_name": class_name,
        "description": description,
        "lecturer_id": lecturer_id,
        "major_id": major_id,
        "status": status,
    }


def _check_major_exists(db: Session, major_id: int):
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
            "Ngành được chọn không tồn tại hoặc đã bị xóa.",
        )
    return major


def _check_duplicate(
    db: Session, class_code: str, class_name: str, exclude_id: int = None
):
    conditions = [
        Administrative.deleted == False,
        or_(
            Administrative.class_code == class_code,
            Administrative.class_name == class_name,
        ),
    ]
    if exclude_id is not None:
        conditions.append(Administrative.id != exclude_id)

    check = db.query(Administrative).filter(and_(*conditions)).first()

    if check is not None:
        raise _error(
            409,
            "Lớp hành chính đã tồn tại!",
            "Mã lớp hoặc tên lớp đã được sử dụng trong hệ thống. Vui lòng kiểm tra lại.",
        )


def get_all(request: Request, db: Session):
    try:
        try:
            page = int(request.query_params.get("page") or 1)
        except ValueError:
            page = 1
        status = request.query_params.get("status")
        keyword = (request.query_params.get("keyword") or "").strip()
        major_filter = request.query_params.get("major_id", "")

        if page < 1:
            page = 1

        base_query = (
            db.query(Administrative, Major.major_name)
            .join(Major, Administrative.major_id == Major.id)
            .filter(
                Administrative.deleted == False,
                Major.deleted == False,
            )
        )

        cntRows = base_query.count()
        cntActive = base_query.filter(Administrative.status == "active").count()
        cntInActive = base_query.filter(Administrative.status == "inactive").count()

        query = base_query

        if status and status != "all":
            query = query.filter(Administrative.status == status)

        if major_filter and major_filter != "all":
            try:
                query = query.filter(Administrative.major_id == int(major_filter))
            except ValueError:
                raise _error(
                    400,
                    "Dữ liệu không hợp lệ!",
                    "Mã ngành dùng để lọc không hợp lệ.",
                )

        if keyword:
            search = f"%{keyword}%"
            query = query.filter(
                or_(
                    collate(Administrative.class_code, COLLATION).like(search),
                    collate(Administrative.class_name, COLLATION).like(search),
                    collate(Major.major_name, COLLATION).like(search),
                )
            )

        cntFiltered = query.count()
        totalPage = math.ceil(cntFiltered / LIMIT_ITEM) if cntFiltered > 0 else 1

        classes = (
            query.order_by(Administrative.id.asc())
            .offset((page - 1) * LIMIT_ITEM)
            .limit(LIMIT_ITEM)
            .all()
        )

        result = [
            _serialize_administrative(admin_class, major_name)
            for admin_class, major_name in classes
        ]

        return {
            "success": True,
            "currentPage": page,
            "totalPage": totalPage,
            "administrative": result,
            "overview": {
                "total": cntRows,
                "cntActive": cntActive,
                "cntInActive": cntInActive,
            },
        }

    except HTTPException:
        raise
    except Exception as e:
        print("LỖI GET ALL ADMINISTRATIVE:", repr(e))
        raise _error(400, "Có lỗi xảy ra!", "Không thể lấy dữ liệu Lớp hành chính")


async def create_administrative(request: Request, db: Session):
    try:
        data = await request.json()
        clean = _validate_administrative_data(data)

        _check_duplicate(db, clean["class_code"], clean["class_name"])
        _check_major_exists(db, clean["major_id"])

        admin_class = Administrative(**clean)
        db.add(admin_class)
        db.commit()
        db.refresh(admin_class)

        return {
            "success": True,
            "title": "Tạo lớp hành chính thành công!",
            "message": "Lớp hành chính mới đã được thêm vào hệ thống. Bạn có thể tiếp tục quản lý thông tin lớp tại danh sách lớp hành chính.",
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print("LỖI CREATE ADMINISTRATIVE:", repr(e))
        raise _error(
            500, "Có lỗi xảy ra!", "Không thể tạo lớp hành chính. Vui lòng thử lại sau."
        )


def delete_administrative(class_id: int, db: Session):
    try:
        detailClass = (
            db.query(Administrative)
            .filter(
                Administrative.id == class_id,
                Administrative.deleted == False,
            )
            .first()
        )

        if detailClass is None:
            raise _error(
                404,
                "Lớp hành chính không tồn tại!",
                f"Không tìm thấy lớp hành chính có mã là: {class_id}",
            )

        detailClass.deleted = True
        detailClass.deleted_at = datetime.now()

        db.commit()
        db.refresh(detailClass)

        return {
            "success": True,
            "title": "Xoá lớp hành chính thành công",
            "message": "Lớp hành chính đã được chuyển vào danh sách đã xóa. Bạn có thể khôi phục lớp này bất cứ lúc nào nếu cần.",
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print("LỖI DELETE ADMINISTRATIVE:", repr(e))
        raise _error(
            500, "Có lỗi xảy ra!", "Không thể xoá lớp hành chính. Vui lòng thử lại sau."
        )


def get_administrative(class_id: int, db: Session):
    try:
        row = (
            db.query(Administrative, Major.major_name)
            .join(Major, Administrative.major_id == Major.id)
            .filter(
                Administrative.id == class_id,
                Administrative.deleted == False,
            )
            .first()
        )

        if row is None:
            raise _error(
                404,
                "Lớp hành chính không tồn tại!",
                f"Không tìm thấy lớp hành chính có mã là: {class_id}",
            )

        admin_class, major_name = row

        return {
            "success": True,
            "detail": _serialize_administrative(admin_class, major_name),
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print("LỖI DETAIL ADMINISTRATIVE:", repr(e))
        raise _error(
            500,
            "Có lỗi xảy ra!",
            "Không thể lấy chi tiết lớp hành chính. Vui lòng thử lại sau.",
        )


async def patch_administrative(class_id: int, request: Request, db: Session):
    try:
        data = await request.json()
        clean = _validate_administrative_data(data)

        admin_class = (
            db.query(Administrative)
            .filter(
                and_(
                    Administrative.id == class_id,
                    Administrative.deleted == False,
                )
            )
            .first()
        )

        if admin_class is None:
            raise _error(
                404,
                "Lớp hành chính không tồn tại!",
                f"Không tồn tại lớp hành chính có mã ID là {class_id}. Vui lòng kiểm tra lại.",
            )

        _check_duplicate(
            db, clean["class_code"], clean["class_name"], exclude_id=class_id
        )
        _check_major_exists(db, clean["major_id"])

        admin_class.class_code = clean["class_code"]
        admin_class.class_name = clean["class_name"]
        admin_class.description = clean["description"]
        admin_class.lecturer_id = clean["lecturer_id"]
        admin_class.major_id = clean["major_id"]
        admin_class.status = clean["status"]

        db.commit()
        db.refresh(admin_class)

        return {
            "success": True,
            "title": "Cập nhật lớp hành chính thành công!",
            "message": "Thông tin lớp hành chính đã được cập nhật thành công.",
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print("LỖI UPDATE ADMINISTRATIVE:", repr(e))
        raise _error(
            500,
            "Có lỗi xảy ra!",
            "Không thể cập nhật thông tin lớp hành chính. Vui lòng thử lại sau.",
        )