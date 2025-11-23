from datetime import datetime
from typing import List, Dict, Optional


class GradeCalculator:
    """Encapsulates GPA calculation logic - improves cohesion"""

    GRADE_POINTS = {"A": 4, "B": 3, "C": 2, "D": 1, "E": 0, "F": 0}

    @staticmethod
    def calculate_gpa(grades: Dict[str, str]) -> float:
        """CC: 1 (reduced from being part of CC=8 method)"""
        if not grades:
            return 0.0

        total_points = sum(
            GradeCalculator.GRADE_POINTS.get(grade, 0)
            for grade in grades.values()
        )
        return round(total_points / len(grades), 2)


class AttendanceCalculator:
    """Encapsulates attendance calculation - improves cohesion"""

    @staticmethod
    def calculate_average_attendance(attendance: Dict[str, List[bool]]) -> float:
        """CC: 2 (reduced from being part of CC=8 method)"""
        if not attendance:
            return 0.0

        attendance_rates = [
            (sum(records) / len(records)) * 100
            for records in attendance.values() if records
        ]

        return sum(attendance_rates) / len(attendance_rates) if attendance_rates else 0.0


class PerformanceEvaluator:
    """Evaluates student performance - Single Responsibility"""

    @staticmethod
    def evaluate(gpa: float, attendance: float) -> str:
        """CC: 3 (extracted from calculate_performance, clear logic)"""
        if gpa >= 3.5 and attendance >= 90:
            return "Excellent performance!"
        elif gpa < 2.0 or attendance < 60:
            return "Warning: Poor performance"
        return "Satisfactory performance"


class Person:
    """Base class for all university persons"""

    def __init__(self, person_id: str, name: str, email: str, phone: Optional[str] = None):
        self.person_id = person_id
        self.name = name
        self.email = email
        self.phone = phone
        self.role = None

    def display_info(self) -> str:
        """CC: 1"""
        return f"ID: {self.person_id}, Name: {self.name}, Email: {self.email}, Phone: {self.phone}"

    def update_contact(self, email: str, phone: Optional[str]) -> None:
        """CC: 1"""
        self.email = email
        self.phone = phone


class Student(Person):
    """Student with reduced responsibilities - improved cohesion"""

    def __init__(self, student_id: str, name: str, email: str, phone: Optional[str] = None):
        super().__init__(student_id, name, email, phone)
        self.role = "Student"
        self.enrolled_courses: List[str] = []  # Only store course codes
        self.grades: Dict[str, str] = {}
        self.attendance: Dict[str, List[bool]] = {}
        self.last_login = datetime.now()

    def add_course(self, course_code: str) -> None:
        """CC: 2 - Reduced coupling, only knows course code"""
        if course_code not in self.enrolled_courses:
            self.enrolled_courses.append(course_code)

    def get_performance_summary(self) -> Dict[str, float or str]:
        """CC: 1 - Delegates to specialized calculators"""
        gpa = GradeCalculator.calculate_gpa(self.grades)
        attendance = AttendanceCalculator.calculate_average_attendance(self.attendance)

        return {
            "gpa": gpa,
            "attendance": attendance,
            "evaluation": PerformanceEvaluator.evaluate(gpa, attendance)
        }


class Course:
    """Course with reduced coupling to Student"""

    def __init__(self, code: str, title: str, credit_hours: int, lecturer_id: Optional[str] = None):
        self.code = code
        self.title = title
        self.credit_hours = credit_hours
        self.lecturer_id = lecturer_id  # Store ID instead of object
        self.enrolled_student_ids: List[str] = []  # IDs instead of objects

    def add_student(self, student_id: str) -> None:
        """CC: 2 - Reduced coupling"""
        if student_id not in self.enrolled_student_ids:
            self.enrolled_student_ids.append(student_id)

    def get_enrollment_count(self) -> int:
        """CC: 1"""
        return len(self.enrolled_student_ids)


class Lecturer(Person):
    """Lecturer with clearer responsibilities"""

    def __init__(self, staff_id: str, name: str, email: str, department: str):
        super().__init__(staff_id, name, email)
        self.role = "Lecturer"
        self.department = department
        self.course_codes: List[str] = []  # Store codes instead of objects

    def add_course(self, course_code: str) -> None:
        """CC: 2"""
        if course_code not in self.course_codes:
            self.course_codes.append(course_code)


class EnrollmentService:
    """Service to handle enrollment - reduces Registrar coupling"""

    @staticmethod
    def enroll_student(student: Student, course: Course) -> bool:
        """CC: 1 - Single responsibility"""
        student.add_course(course.code)
        course.add_student(student.person_id)
        return True


class GradeService:
    """Service to handle grade submission - improves cohesion"""

    @staticmethod
    def submit_grade(student: Student, course_code: str, grade: str) -> None:
        """CC: 1"""
        student.grades[course_code] = grade


class Registrar:
    """Registrar with reduced coupling (CBO: 0 direct, uses service layer)"""

    def __init__(self):
        self.students: Dict[str, Student] = {}
        self.courses: Dict[str, Course] = {}
        self.lecturers: Dict[str, Lecturer] = {}

    def add_student(self, student: Student) -> None:
        """CC: 1"""
        self.students[student.person_id] = student

    def add_course(self, course: Course) -> None:
        """CC: 1"""
        self.courses[course.code] = course

    def add_lecturer(self, lecturer: Lecturer) -> None:
        """CC: 1"""
        self.lecturers[lecturer.person_id] = lecturer

    def get_student(self, student_id: str) -> Optional[Student]:
        """CC: 1"""
        return self.students.get(student_id)

    def get_course(self, course_code: str) -> Optional[Course]:
        """CC: 1"""
        return self.courses.get(course_code)


class ReportGenerator:
    """Extracted reporting logic - Single Responsibility Principle"""

    @staticmethod
    def generate_course_report(course: Course, registrar: Registrar) -> str:
        """CC: 2"""
        lecturer = registrar.lecturers.get(course.lecturer_id) if course.lecturer_id else None
        lecturer_name = lecturer.name if lecturer else "TBA"

        lines = [
            f"{course.code}: {course.title}, Credits: {course.credit_hours}, Lecturer: {lecturer_name}",
            "Enrolled students:"
        ]

        for student_id in course.enrolled_student_ids:
            student = registrar.students.get(student_id)
            if student:
                lines.append(f"- {student.name}")

        return "\n".join(lines)

    @staticmethod
    def generate_lecturer_report(lecturer: Lecturer, registrar: Registrar) -> str:
        """CC: 2"""
        lines = [f"Lecturer: {lecturer.name}"]

        for course_code in lecturer.course_codes:
            course = registrar.courses.get(course_code)
            if course:
                lines.append(f"Teaching: {course.title} ({course.get_enrollment_count()} students)")

        return "\n".join(lines)

    @staticmethod
    def generate_student_report(student: Student) -> str:
        """CC: 1"""
        perf = student.get_performance_summary()
        return (f"{student.name} - GPA: {perf['gpa']}, "
                f"Attendance: {perf['attendance']:.1f}% - {perf['evaluation']}")

    @staticmethod
    def generate_full_report(registrar: Registrar) -> str:
        """CC: 4 (reduced from complex method, but cleaner structure)"""
        sections = ["=== Full University Report ===\n"]

        sections.append("=== COURSES ===")
        for course in registrar.courses.values():
            sections.append(ReportGenerator.generate_course_report(course, registrar))
            sections.append("")

        sections.append("=== LECTURERS ===")
        for lecturer in registrar.lecturers.values():
            sections.append(ReportGenerator.generate_lecturer_report(lecturer, registrar))
            sections.append("")

        sections.append("=== STUDENTS ===")
        for student in registrar.students.values():
            sections.append(ReportGenerator.generate_student_report(student))

        return "\n".join(sections)


def main():
    """Refactored main - clearer structure"""
    registrar = Registrar()

    # Create courses
    c1 = Course("CS101", "Intro to Programming", 3)
    c2 = Course("CS201", "Data Structures", 4)
    registrar.add_course(c1)
    registrar.add_course(c2)

    # Create lecturer and assign course
    l1 = Lecturer("L001", "Dr. Smith", "smith@uni.com", "CS")
    registrar.add_lecturer(l1)
    l1.add_course("CS101")
    c1.lecturer_id = l1.person_id

    # Create students and add them
    s1 = Student("S001", "Alice", "alice@uni.com")
    s2 = Student("S002", "Bob", "bob@uni.com")
    registrar.add_student(s1)
    registrar.add_student(s2)

    # Enroll students
    EnrollmentService.enroll_student(s1, c1)
    EnrollmentService.enroll_student(s2, c1)

    # Submit grades
    GradeService.submit_grade(s1, "CS101", "A")
    GradeService.submit_grade(s2, "CS101", "A")

    # Record attendance
    s1.attendance["CS101"] = [True, True, False, True]
    s2.attendance["CS101"] = [True, False, True, False]

    # Print full report
    print(ReportGenerator.generate_full_report(registrar))


if __name__ == "__main__":
    main()
