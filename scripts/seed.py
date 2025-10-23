# scripts/seed.py
import argparse
import json
import logging
import os

# logging setup (supports either structure)
try:
    from gradebook.logging_config import setup_logging  # gradebook/logging_config.py
except ModuleNotFoundError:
    try:
        from gradebook.logging.config import setup_logging  # gradebook/logging/config.py
    except ModuleNotFoundError:
        setup_logging = None  # fallback later

from gradebook import service
import gradebook.storage as storage


def write_empty(path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"students": [], "courses": [], "enrollments": []}, f, indent=2)


def main():
    parser = argparse.ArgumentParser(description="Seed sample data into the gradebook JSON.")
    parser.add_argument(
        "--path",
        default=storage.DEFAULT_PATH,
        help=f"Output JSON path (default: {storage.DEFAULT_PATH})"
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset file to empty structure before seeding."
    )
    args = parser.parse_args()

    # configure logging
    if setup_logging:
        setup_logging()  # writes logs/app.log
    else:
        os.makedirs("logs", exist_ok=True)
        logging.basicConfig(
            filename=os.path.join("logs", "app.log"),
            level=logging.INFO,
            format="%(asctime)s %(levelname)s %(name)s: %(message)s",
            encoding="utf-8",
        )
    logger = logging.getLogger(__name__)

    path = args.path
    logger.info("Seeding gradebook at %s (reset=%s)", path, args.reset)

    # IMPORTANT: point the service/storage to the chosen file
    storage.DEFAULT_PATH = path

    if args.reset or not os.path.exists(path):
        write_empty(path)
        logger.info("Initialized empty gradebook at %s", path)

    # ---- Seed data via service layer (idempotent) ----
    # Students
    for name in ("Alice", "Bob", "Cara"):
        try:
            sid = service.add_student(name)
            logger.info("Added student %s (id=%s)", name, sid)
        except Exception as e:
            logger.info("Student %s may already exist: %s", name, e)

    # Courses
    for code, title in (("CS101", "Intro to CS"), ("MATH201", "Discrete Math")):
        try:
            service.add_course(code, title)
            logger.info("Added course %s - %s", code, title)
        except Exception as e:
            logger.info("Course %s may already exist: %s", code, e)

    # Look up student IDs from storage to be robust
    data_now = storage.load_data(path)
    name_to_id = {s["name"]: s["id"] for s in data_now["students"]}

    # Enrollments
    enroll_ops = [
        ("Alice", "CS101"),
        ("Alice", "MATH201"),
        ("Bob", "CS101"),
        ("Cara", "MATH201"),
    ]
    for student_name, course_code in enroll_ops:
        sid = name_to_id.get(student_name)
        if sid is None:
            logger.error("Missing student %s; skipping enrollment", student_name)
            continue
        try:
            service.enroll(sid, course_code)
            logger.info("Enrolled %s (id=%s) in %s", student_name, sid, course_code)
        except Exception as e:
            logger.info("Enrollment %s/%s may already exist: %s", sid, course_code, e)

    # Grades
    grade_ops = [
        ("Alice", "CS101", 90),
        ("Alice", "CS101", 95),
        ("Alice", "MATH201", 88),
        ("Bob",   "CS101", 76),
        ("Bob",   "CS101", 82),
        ("Cara",  "MATH201", 93),
        ("Cara",  "MATH201", 89),
    ]
    for student_name, course_code, grade in grade_ops:
        sid = name_to_id.get(student_name)
        if sid is None:
            logger.error("Missing student %s; skipping grade", student_name)
            continue
        try:
            service.add_grade(sid, course_code, grade)
            logger.info("Added grade %s for %s (%s)", grade, student_name, course_code)
        except Exception as e:
            logger.info("Could not add grade for %s/%s: %s", sid, course_code, e)

    # Summary
    data = storage.load_data(path)
    print("✅ Seed complete.")
    print(f" Students:    {len(data['students'])}")
    print(f" Courses:     {len(data['courses'])}")
    print(f" Enrollments: {len(data['enrollments'])}")


if __name__ == "__main__":
    main()
