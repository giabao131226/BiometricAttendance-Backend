from sqlalchemy.orm import Session
from app.database.database import SessionLocal
from sqlalchemy import text 


def seed_account(db: Session):
    db = SessionLocal()
    try:
        sql = text("""INSERT INTO accounts (password, role, status, deleted) VALUES
('123456', 'student', 'active', FALSE),
('123456', 'student', 'active', FALSE),
('123456', 'student', 'active', FALSE),
('123456', 'student', 'active', FALSE),
('123456', 'student', 'active', FALSE),
('123456', 'teacher', 'active', FALSE),
('123456', 'teacher', 'active', FALSE),
('123456', 'teacher', 'active', FALSE),
('123456', 'university', 'active', FALSE),
('123456', 'university', 'active', FALSE);
""")

        db.execute(sql)
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"System error: {e}")
    finally:
        db.close()