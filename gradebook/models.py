class Student:
    def __init__(self, id, name):
        if not isinstance(id, int) or id < 0:
            raise ValueError("ID must be a non-negative integer")
        self.__id = id
        if not name:
            raise ValueError('Name cannot be empty')
        self.__name = name

    def __str__(self):
        return f'ID: {self.__id}, name: {self.__name}'

    def get_id(self):
        return self.__id

    def get_name(self):
        return self.__name

class Course:
    def __init__(self, code, title):
        if not code:
            raise ValueError('Code cannot be empty')
        if not title:
            raise ValueError('Title cannot be empty')
        self.__code = code
        self.__title = title

    def get_code(self):
        return self.__code

    def get_title(self):
        return self.__title

    def __str__(self):
        return f'Course Code: {self.__code}, Course Title: {self.__title}'


class Enrollment:
    def __init__(self, student_id, course_code, grades):
        if not isinstance(student_id, int) or student_id < 0:
            raise ValueError('It should be a non negative integer')
        if not course_code:
            raise ValueError('Course Code cannot be empty')
        if not isinstance(grades, list):
            raise ValueError('Grades should be on a list')
        for i in grades:
            if i < 0 or i > 100:
                raise ValueError('Grades must be between 0 and 100')

        self.__student_id = student_id
        self.__course_code = course_code
        self.__grades = grades

    def get_student_id(self):
        return self.__student_id

    def get_course_code(self):
        return self.__course_code

    def get_grades(self):
        return self.__grades



    def __str__(self):
        return f'Student ID: {self.__student_id}, Course Code: {self.__course_code}, Grades: {self.__grades}'




