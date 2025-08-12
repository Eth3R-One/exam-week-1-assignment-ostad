import json
import os

# ========== CLASSES ==========

class Person:
    def __init__(self, name, age, address):
        self.name = name
        self.age = age
        self.address = address

    def display_person_info(self):
        print(f"Name: {self.name}")
        print(f"Age: {self.age}")
        print(f"Address: {self.address}")


class Student(Person):
    def __init__(self, name, age, address, student_id, grades=None, courses=None):
        super().__init__(name, age, address)
        self.student_id = student_id
        # grades stored keyed by course_code internally, e.g. {"PHY101": "A"}
        self.grades = grades if grades is not None else {}
        # courses stored as list of course_codes, e.g. ["PHY101"]
        self.courses = courses if courses is not None else []

    def enroll_course(self, course_code):
        if course_code in self.courses:
            return False
        self.courses.append(course_code)
        return True

    def add_grade(self, course_code, grade):
        if course_code not in self.courses:
            return False
        self.grades[course_code] = grade
        return True

    def display_student_info(self, course_lookup=None):
        # course_lookup: dict course_code -> Course object (optional) to show course names
        print("\nStudent Information:")
        self.display_person_info()
        print(f"ID: {self.student_id}")
        if self.courses:
            if course_lookup:
                course_names = [course_lookup[c].course_name if c in course_lookup else c for c in self.courses]
                print("Enrolled Courses: " + ", ".join(course_names))
            else:
                print("Enrolled Courses: " + ", ".join(self.courses))
        else:
            print("Enrolled Courses: None")
        # display grades with course names if lookup given
        if self.grades:
            if course_lookup:
                readable = { (course_lookup[c].course_name if c in course_lookup else c): g for c, g in self.grades.items() }
                print("Grades: " + str(readable))
            else:
                print("Grades: " + str(self.grades))
        else:
            print("Grades: {}")

    def to_dict(self):
        return {
            "name": self.name,
            "age": self.age,
            "address": self.address,
            "student_id": self.student_id,
            "grades": self.grades,     # keyed by course_code
            "courses": self.courses,   # list of course_codes
        }

    @classmethod
    def from_dict(cls, d):
        return cls(d["name"], d["age"], d["address"], d["student_id"], d.get("grades", {}), d.get("courses", []))


class Course:
    def __init__(self, course_name, course_code, instructor, students=None):
        self.course_name = course_name
        self.course_code = course_code
        self.instructor = instructor
        # runtime: list of Student objects. For JSON, convert to list of student_ids.
        self.students = students if students is not None else []

    def add_student(self, student_obj):
        # student_obj is Student instance
        if student_obj in self.students:
            return False
        self.students.append(student_obj)
        return True

    def display_course_info(self):
        print("\nCourse Information:")
        print(f"Course Name: {self.course_name}")
        print(f"Code: {self.course_code}")
        print(f"Instructor: {self.instructor}")
        if self.students:
            names = [s.name for s in self.students]
            print("Enrolled Students: " + ", ".join(names))
        else:
            print("Enrolled Students: None")

    def to_dict(self):
        # convert student objects to their IDs for JSON
        return {
            "course_name": self.course_name,
            "course_code": self.course_code,
            "instructor": self.instructor,
            "students": [s.student_id for s in self.students],
        }

    @classmethod
    def from_dict(cls, d):
        # students will be linked later (we only have IDs here)
        return cls(d["course_name"], d["course_code"], d["instructor"], students=d.get("students", []))


# ========== CONTROLLER / SYSTEM ==========

class StudentManagementSystem:
    DATA_FILE = "data.json"

    def __init__(self):
        # students: id -> Student
        self.students = {}
        # courses: code -> Course (with course.students as Student objects after linking)
        self.courses = {}

    # ---------- Add / Create ----------
    def add_new_student(self):
        name = input("Enter Name: ").strip()
        age = self._get_int_input("Enter Age: ")
        address = input("Enter Address: ").strip()
        student_id = input("Enter Student ID: ").strip()
        if student_id in self.students:
            print(f"Student ID {student_id} already exists.")
            return
        s = Student(name, age, address, student_id)
        self.students[student_id] = s
        print(f"Student {name} (ID: {student_id}) added successfully.")

    def add_new_course(self):
        course_name = input("Enter Course Name: ").strip()
        course_code = input("Enter Course Code: ").strip()
        instructor = input("Enter Instructor: ").strip()
        if course_code in self.courses:
            print(f"Course Code {course_code} already exists.")
            return
        c = Course(course_name, course_code, instructor)
        self.courses[course_code] = c
        print(f"Course {course_name} (Code: {course_code}) created with instructor {instructor}.")

    # ---------- Enrollment ----------
    def enroll_student_in_course(self):
        student_id = input("Enter Student ID: ").strip()
        course_code = input("Enter Course Code: ").strip()

        if not self._exists_student(student_id) or not self._exists_course(course_code):
            return

        student = self.students[student_id]
        course = self.courses[course_code]

        # ensure not already enrolled
        if course_code in student.courses:
            print(f"Student {student.name} (ID: {student_id}) is already enrolled in {course.course_name} (Code: {course_code}).")
            return

        # enroll both sides
        student.enroll_course(course_code)
        course.add_student(student)
        print(f"Student {student.name} (ID: {student_id}) enrolled in {course.course_name} (Code: {course_code}).")

    # ---------- Grading ----------
    def add_grade_for_student(self):
        student_id = input("Enter Student ID: ").strip()
        course_code = input("Enter Course Code: ").strip()

        if not self._exists_student(student_id) or not self._exists_course(course_code):
            return

        student = self.students[student_id]
        course = self.courses[course_code]

        # ensure student is enrolled in course
        if course_code not in student.courses:
            print(f"Student {student_id} is not enrolled in {course_code}. Cannot add grade.")
            return

        grade = input("Enter Grade: ").strip().upper()
        student.add_grade(course_code, grade)
        # find course name for message
        print(f"Grade {grade} added for {student.name} in {course.course_name}.")

    # ---------- Display ----------
    def display_student_details(self):
        student_id = input("Enter Student ID: ").strip()
        if student_id not in self.students:
            print(f"Student ID {student_id} not found.")
            return
        # pass course lookup so student display shows course names
        self.students[student_id].display_student_info(course_lookup=self.courses)

    def display_course_details(self):
        course_code = input("Enter Course Code: ").strip()
        if course_code not in self.courses:
            print(f"Course Code {course_code} not found.")
            return
        self.courses[course_code].display_course_info()

    # ---------- Save / Load ----------
    def save_data(self):
        # To save: convert students and courses to dicts
        data = {
            "students": [s.to_dict() for s in self.students.values()],
            "courses": [self._course_to_serializable(c) for c in self.courses.values()],
        }
        try:
            with open(self.DATA_FILE, "w") as f:
                json.dump(data, f, indent=4)
            print("All student and course data saved successfully.")
        except Exception as e:
            print("Error while saving data:", e)

    def load_data(self):
        if not os.path.exists(self.DATA_FILE):
            print("No saved data found.")
            return
        try:
            with open(self.DATA_FILE, "r") as f:
                data = json.load(f)
        except json.JSONDecodeError:
            print("Error reading data file.")
            return
        except Exception as e:
            print("Error loading data:", e)
            return

        # Recreate students (with courses & grades as stored)
        self.students = {}
        for sdict in data.get("students", []):
            s = Student.from_dict(sdict)
            self.students[s.student_id] = s

        # Recreate courses (temporary: students field contains student_ids)
        self.courses = {}
        for cdict in data.get("courses", []):
            # from_dict will set course.students to a list of IDs for now
            c = Course.from_dict(cdict)
            self.courses[c.course_code] = c

        # Link course.students to Student objects and ensure consistency
        for course in list(self.courses.values()):
            linked_students = []
            for sid in course.students:  # currently SID strings
                if sid in self.students:
                    linked_students.append(self.students[sid])
                    # ensure student's courses contains this course_code
                    if course.course_code not in self.students[sid].courses:
                        self.students[sid].courses.append(course.course_code)
            course.students = linked_students

        print("Data loaded successfully.")

    # ---------- Helpers ----------
    def _exists_student(self, student_id):
        if student_id not in self.students:
            print(f"Student ID {student_id} not found.")
            return False
        return True

    def _exists_course(self, course_code):
        if course_code not in self.courses:
            print(f"Course Code {course_code} not found.")
            return False
        return True

    def _get_int_input(self, prompt):
        while True:
            val = input(prompt).strip()
            try:
                return int(val)
            except ValueError:
                print("Invalid input. Please enter a valid number.")

    def _course_to_serializable(self, course):
        # Course.students currently list of Student objects — convert to IDs
        return {
            "course_name": course.course_name,
            "course_code": course.course_code,
            "instructor": course.instructor,
            "students": [s.student_id for s in course.students],
        }

    # ---------- CLI Loop ----------
    def run(self):
        while True:
            print("\n==== Student Management System ====")
            print("1. Add New Student")
            print("2. Add New Course")
            print("3. Enroll Student in Course")
            print("4. Add Grade for Student")
            print("5. Display Student Details")
            print("6. Display Course Details")
            print("7. Save Data to File")
            print("8. Load Data from File")
            print("0. Exit")

            choice = input("Select Option: ").strip()
            if choice == "1":
                self.add_new_student()
            elif choice == "2":
                self.add_new_course()
            elif choice == "3":
                self.enroll_student_in_course()
            elif choice == "4":
                self.add_grade_for_student()
            elif choice == "5":
                self.display_student_details()
            elif choice == "6":
                self.display_course_details()
            elif choice == "7":
                self.save_data()
            elif choice == "8":
                self.load_data()
            elif choice == "0":
                print("Exiting Student Management System. Goodbye!")
                break
            else:
                print("Invalid option. Please try again.")


# ========== MAIN ==========
if __name__ == "__main__":
    sms = StudentManagementSystem()
    sms.run()
