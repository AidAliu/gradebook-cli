"""Service layer for students, courses, enrollments, and grades."""

from .storage import load_data, save_data
from .models import Student, Enrollment, Course


def add_student(name):
    """Create a new student and return the generated student ID."""
    data = load_data()
    new_id = (max(s['id'] for s in data['students']) + 1) if data['students'] else 1
    student = Student(new_id, name)
    data['students'].append({'id': student.get_id(), 'name': student.get_name()})
    save_data(data)
    return new_id


def add_course(code, title):
    """Create a new course with a unique code; raise ValueError if duplicate."""
    data = load_data()

    if any(c["code"] == code for c in data["courses"]):
        raise ValueError(f"Course {code} already exists.")

    course = Course(code, title)
    data["courses"].append({"code": course.get_code(), "title": course.get_title()})
    save_data(data)


def enroll(student_id, course_code):
    """Enroll a student into a course; raise ValueError on unknown IDs or duplicates."""
    data = load_data()

    if not any(s["id"] == student_id for s in data["students"]):
        raise ValueError(f"Student {student_id} not found.")
    if not any(c["code"] == course_code for c in data["courses"]):
        raise ValueError(f"Course {course_code} not found.")

    if any(
        e["student_id"] == student_id and e["course_code"] == course_code
        for e in data["enrollments"]
    ):
        raise ValueError("Student already enrolled in that course.")

    enrollment = Enrollment(student_id, course_code, [])
    data["enrollments"].append(
        {
            "student_id": enrollment.get_student_id(),
            "course_code": enrollment.get_course_code(),
            "grades": enrollment.get_grades(),
        }
    )
    save_data(data)


def add_grade(student_id, course_code, grade):
    """Append a grade (0–100) to a student's enrollment; raise if not enrolled."""
    if not (0 <= grade <= 100):
        raise ValueError("Grade must be between 0-100")

    data = load_data()

    for rec in data['enrollments']:
        if rec['course_code'] == course_code and rec['student_id'] == student_id:
            rec['grades'].append(grade)
            save_data(data)
            return

    raise ValueError("Enrollment not found for that student/course.")


def list_students(sort_by=None):
    """Return Student objects sorted by 'id' or 'name' (default 'name')."""
    data = load_data()
    students = [Student(s['id'], s['name']) for s in data['students']]

    if sort_by == 'id':
        return sorted(students, key=lambda x: x.get_id())
    elif sort_by == 'name' or sort_by is None:
        return sorted(students, key=lambda x: x.get_name().lower())
    else:
        raise ValueError("Invalid sort option for students. Use 'id' or 'name'.")


def list_courses(sort_by=None):
    """Return Course objects sorted by 'code' (default) or 'title'."""
    data = load_data()
    courses = [Course(c['code'], c['title']) for c in data['courses']]

    if sort_by == 'title':
        return sorted(courses, key=lambda c: c.get_title().lower())
    elif sort_by == 'code' or sort_by is None:
        return sorted(courses, key=lambda c: c.get_code().lower())
    else:
        raise ValueError("Invalid sort option for courses. Use 'code' or 'title'.")


def list_enrollments(sort_by=None):
    """Return Enrollment objects sorted by 'student' (default) or 'course'."""
    data = load_data()
    enrollments = [
        Enrollment(e['student_id'], e['course_code'], e['grades'])
        for e in data['enrollments']
    ]

    if sort_by == 'course':
        return sorted(enrollments, key=lambda e: e.get_course_code())
    elif sort_by == 'student' or sort_by is None:
        return sorted(enrollments, key=lambda e: e.get_student_id())
    else:
        raise ValueError("Invalid sort option for enrollments. Use 'student' or 'course'.")


def compute_average(student_id, course_code):
    """Compute and return the mean grade for a student's course; raise if none."""
    data = load_data()

    for e in data['enrollments']:
        if student_id == e['student_id'] and course_code == e['course_code']:
            if not e['grades']:
                raise ValueError("No grades recorded for this enrollment.")
            total = sum(e['grades'])
            count = len(e['grades'])
            return total / count

    raise ValueError("Enrollment not found for that student/course")


def compute_gpa(student_id):
    """Compute and return the GPA as the mean of course averages for a student."""
    data = load_data()
    total = 0
    count = 0

    for rec in data['enrollments']:
        if student_id == rec['student_id']:
            total += compute_average(student_id, rec['course_code'])
            count += 1

    if count != 0:
        return total / count

    raise ValueError("No enrollments found for that student.")
