import re

def parse_name(value: str) -> str:
    if value is None:
        raise ValueError("Name is required.")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("Name cannot be empty.")
    return cleaned

def parse_course_code(value: str) -> str:
    if value is None:
        raise ValueError("Course code is required.")
    cleaned = value.strip().upper()
    if not cleaned:
        raise ValueError("Course code cannot be empty.")
    if not re.fullmatch(r"[A-Z][A-Z0-9-]*", cleaned):
        raise ValueError("Invalid course code format. Use letters/digits/dashes (e.g., CS101 or MATH-201).")
    return cleaned

def parse_student_id(value: int) -> int:
    if value is None:
        raise ValueError("Student ID is required.")
    if value <= 0:
        raise ValueError("Student ID must be a positive integer.")
    return value

def parse_grade(value: int) -> int:
    if value is None:
        raise ValueError("Grade is required.")
    if not (0 <= value <= 100):
        raise ValueError("Grade must be between 0 and 100.")
    return value
