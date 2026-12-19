from sqlalchemy.orm import Session
from app.database.database import SessionLocal
from sqlalchemy import text

def seed_lecture(db: Session):
    db = SessionLocal()
    try:
        sql = text("""INSERT INTO Lecture (
    lecture_code,
    name,
    phone,
    email,
    department_id,
    date_of_birth,
    gender,
    degree,
    account_id
) VALUES
('GV001', 'Nguyễn Văn An', '0912345001', 'an@gmail.com', 1, '1985-03-12', 'Nam', 'Tiến sĩ', 1),
('GV002', 'Trần Thị Bình', '0912345002', 'binh@gmail.com', 2, '1987-06-20', 'Nữ', 'Thạc sĩ', 2),
('GV003', 'Lê Văn Cường', '0912345003', 'cuong@gmail.com', 3, '1982-11-15', 'Nam', 'Tiến sĩ', 3),
('GV004', 'Phạm Thị Dung', '0912345004', 'dung@gmail.com', 4, '1990-02-25', 'Nữ', 'Thạc sĩ', 4),
('GV005', 'Hoàng Văn Đức', '0912345005', 'duc@gmail.com', 5, '1984-09-10', 'Nam', 'Phó giáo sư', 5),
('GV006', 'Vũ Thị Hạnh', '0912345006', 'hanh@gmail.com', 1, '1988-12-05', 'Nữ', 'Tiến sĩ', 6),
('GV007', 'Đặng Văn Hùng', '0912345007', 'hung@gmail.com', 2, '1986-04-18', 'Nam', 'Thạc sĩ', 7),
('GV008', 'Bùi Thị Lan', '0912345008', 'lan@gmail.com', 3, '1991-07-22', 'Nữ', 'Thạc sĩ', 8),
('GV009', 'Đỗ Văn Minh', '0912345009', 'minh@gmail.com', 4, '1983-01-30', 'Nam', 'Tiến sĩ', 9),
('GV010', 'Ngô Thị Nga', '0912345010', 'nga@gmail.com', 5, '1989-10-14', 'Nữ', 'Giáo sư', 10);
""")
        db.execute(sql)
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"System error: {e}")
    finally:
        db.close();