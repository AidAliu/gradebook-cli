import argparse
import logging

from gradebook.service import (
    add_student, add_course, enroll, add_grade,
    list_students, list_courses, list_enrollments,
    compute_average, compute_gpa
)
from gradebook.validators import (
    parse_name, parse_course_code, parse_student_id, parse_grade
)
from gradebook.logging_config import setup_logging

setup_logging()
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description='Gradebook CLI')
    subparsers = parser.add_subparsers(dest='command', required=True)

    # add-student
    p_add_student = subparsers.add_parser('add-student', help='Add a new student to the system')
    p_add_student.add_argument('--name', required=True, help='The name of the student to add')

    # add-course
    p_add_course = subparsers.add_parser('add-course', help='Add a new course to the system')
    p_add_course.add_argument('--code', required=True, help='The code of the course to add')
    p_add_course.add_argument('--title', required=True, help='The title of the course to add')

    # enroll
    p_enroll = subparsers.add_parser('enroll', help='Enroll student in a new course')
    p_enroll.add_argument('--student-id', required=True, type=int, help='The id of the student enrolled')
    p_enroll.add_argument('--course', required=True, help='The course the student is enrolling')

    # add-grade
    p_add_grade = subparsers.add_parser('add-grade', help='Add a grade to a student')
    p_add_grade.add_argument('--student-id', required=True, type=int, help='The id of the student you want to grade')
    p_add_grade.add_argument('--course', required=True, help='The course this student is being graded')
    p_add_grade.add_argument('--grade', required=True, type=int, help='The grade you give this student')

    # list
    p_list = subparsers.add_parser('list', help='List students, courses, or enrollments')
    p_list.add_argument('entity', choices=['students', 'courses', 'enrollments'], help='Which entity to list')
    p_list.add_argument('--sort', help='Optional: students[id|name], courses[code|title], enrollments[student|course]')

    # avg
    p_avg = subparsers.add_parser('avg', help='Average grade of a student in a course')
    p_avg.add_argument('--student-id', type=int, required=True, help='This student average grade')
    p_avg.add_argument('--course', required=True, help='Course')

    # gpa
    p_gpa = subparsers.add_parser('gpa', help='Gpa of a specific student')
    p_gpa.add_argument('--student-id', type=int, required=True, help='The id of the students gpa')

    args = parser.parse_args()
    logger.info("Command '%s' called with args=%s", args.command, vars(args))

    if args.command == 'add-student':
        try:
            name = parse_name(args.name)
            add_student(name)
            logger.info("add-student success name=%s", name)
            print(f"✅ Student {name} added")
        except ValueError as e:
            logger.error("add-student user error: %s", e)
            print(f"❌ {e}")
        except Exception as e:
            logger.exception("add-student unexpected error")
            print(f"❌ Unexpected error: {e}")

    elif args.command == 'add-course':
        try:
            code = parse_course_code(args.code)
            title = parse_name(args.title)
            add_course(code, title)
            logger.info("add-course success code=%s title=%s", code, title)
            print(f"✅ Course {code} - {title} added")
        except ValueError as e:
            logger.error("add-course user error: %s", e)
            print(f"❌ {e}")
        except Exception as e:
            logger.exception("add-course unexpected error")
            print(f"❌ Unexpected error: {e}")

    elif args.command == 'enroll':
        try:
            student_id = parse_student_id(args.student_id)
            course = parse_course_code(args.course)
            enroll(student_id, course)
            logger.info("enroll success student_id=%s course=%s", student_id, course)
            print(f"✅ Student with ID {student_id} added to {course}")
        except ValueError as e:
            logger.error("enroll user error: %s", e)
            print(f"❌ {e}")
        except Exception as e:
            logger.exception("enroll unexpected error")
            print(f"❌ Unexpected error: {e}")

    elif args.command == 'add-grade':
        try:
            student_id = parse_student_id(args.student_id)
            course = parse_course_code(args.course)
            grade = parse_grade(args.grade)
            add_grade(student_id, course, grade)
            logger.info("add-grade success student_id=%s course=%s grade=%s", student_id, course, grade)
            print(f"✅ Student with ID {student_id} was graded {grade} on the course {course}")
        except ValueError as e:
            logger.error("add-grade user error: %s", e)
            print(f"❌ {e}")
        except Exception as e:
            logger.exception("add-grade unexpected error")
            print(f"❌ Unexpected error: {e}")

    elif args.command == 'list':
        try:
            if args.entity == 'students':
                students = list_students(args.sort)
                logger.info("list students success count=%d sort=%s", len(students), args.sort)
                print('Students:')
                for s in students:
                    print(f" ID {s.get_id()}: {s.get_name()}")
            elif args.entity == 'courses':
                courses = list_courses(args.sort)
                logger.info("list courses success count=%d sort=%s", len(courses), args.sort)
                print('Courses:')
                for c in courses:
                    print(f"  {c.get_code()} - {c.get_title()}")
            elif args.entity == 'enrollments':
                enrollments = list_enrollments(args.sort)
                logger.info("list enrollments success count=%d sort=%s", len(enrollments), args.sort)
                print('Enrollments:')
                for e in enrollments:
                    grades = ', '.join(map(str, e.get_grades())) if e.get_grades() else 'No grades'
                    print(f"  Student {e.get_student_id()} → {e.get_course_code()} | Grades: {grades}")
        except ValueError as e:
            logger.error("list user error: %s", e)
            print(f"❌ {e}")
        except Exception as e:
            logger.exception("list unexpected error")
            print(f"❌ Unexpected error: {e}")

    elif args.command == 'avg':
        try:
            student_id = parse_student_id(args.student_id)
            course = parse_course_code(args.course)
            avg = compute_average(student_id, course)
            logger.info("avg success student_id=%s course=%s avg=%.2f", student_id, course, avg)
            print(f"📊 Student {student_id} average in {course}: {avg:.2f}")
        except ValueError as e:
            logger.error("avg user error: %s", e)
            print(f"❌ {e}")
        except Exception as e:
            logger.exception("avg unexpected error")
            print(f"❌ Unexpected error: {e}")

    elif args.command == 'gpa':
        try:
            student_id = parse_student_id(args.student_id)
            gpa = compute_gpa(student_id)
            logger.info("gpa success student_id=%s gpa=%.2f", student_id, gpa)
            print(f"🎓 Student {student_id} GPA: {gpa:.2f}")
        except ValueError as e:
            logger.error("gpa user error: %s", e)
            print(f"❌ {e}")
        except Exception as e:
            logger.exception("gpa unexpected error")
            print(f"❌ Unexpected error: {e}")


if __name__ == '__main__':
    main()
