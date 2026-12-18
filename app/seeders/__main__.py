from app.seeders.faculty_seeder import seed_faculties
<<<<<<< Updated upstream

def run():
    seed_faculties()
=======
from app.seeders.major_seeder import seed_majors
from app.seeders.department_seeders import seed_department
from app.seeders.subject_seeder import seed_subjects
from app.seeders.account_seeder import seed_account
from app.seeders.lecture_seeder import seed_lecture

def run():
    db = SessionLocal()

    try:
        seed_faculties(db)
        seed_majors(db)
        seed_department(db)
        seed_subjects(db)
        seed_account(db)
        seed_lecture(db)
    except Exception as e:
        db.rollback()
        print(f"Lỗi khi seed dữ liệu: {e}")
    finally:
        db.close()
>>>>>>> Stashed changes

if __name__ == "__main__":
    run()