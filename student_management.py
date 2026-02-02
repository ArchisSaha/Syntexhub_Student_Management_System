import json
import os
from datetime import datetime
from typing import List, Dict, Optional


class Student:
    """Class representing a student with name, ID, and grade."""
    
    def __init__(self, student_id: str, name: str, grade: str):
        """
        Initialize a Student object.
        
        Args:
            student_id (str): Unique student ID
            name (str): Student's name
            grade (str): Student's grade (e.g., 'A', 'B', 'C', etc.)
        """
        self.student_id = student_id
        self.name = name
        self.grade = grade.upper()  # Store grade in uppercase for consistency
    
    def to_dict(self) -> Dict:
        """Convert Student object to dictionary for JSON serialization."""
        return {
            'student_id': self.student_id,
            'name': self.name,
            'grade': self.grade
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Student':
        """Create Student object from dictionary."""
        return cls(data['student_id'], data['name'], data['grade'])
    
    def __str__(self) -> str:
        """String representation of Student for display."""
        return f"ID: {self.student_id:<8} | Name: {self.name:<20} | Grade: {self.grade}"
    
    def __repr__(self) -> str:
        """Representation of Student for debugging."""
        return f"Student(ID={self.student_id}, Name={self.name}, Grade={self.grade})"


class StudentManager:
    """Manager class to handle student operations and file persistence."""
    
    def __init__(self, filename: str = 'students.json'):
        """
        Initialize StudentManager with a JSON file for persistence.
        
        Args:
            filename (str): Name of the JSON file to store student data
        """
        self.filename = filename
        self.students: Dict[str, Student] = {}  # Dictionary for quick ID lookup
        self.load_students()
    
    def add_student(self, student_id: str, name: str, grade: str) -> bool:
        """
        Add a new student to the system.
        
        Args:
            student_id (str): Unique student ID
            name (str): Student's name
            grade (str): Student's grade
        
        Returns:
            bool: True if student was added successfully, False if ID already exists
        """
        # Validate that student ID is unique
        if student_id in self.students:
            print(f"Error: Student ID '{student_id}' already exists!")
            return False
        
        # Validate grade format (single uppercase letter)
        if not self._is_valid_grade(grade):
            print(f"Error: Grade '{grade}' is invalid. Please use single letter (A-F).")
            return False
        
        # Create and add the student
        student = Student(student_id, name.strip(), grade)
        self.students[student_id] = student
        self.save_students()
        print(f"✓ Student '{name}' added successfully!")
        return True
    
    def update_student(self, student_id: str, name: Optional[str] = None, 
                      grade: Optional[str] = None) -> bool:
        """
        Update an existing student's information.
        
        Args:
            student_id (str): Student ID to update
            name (str, optional): New name (if provided)
            grade (str, optional): New grade (if provided)
        
        Returns:
            bool: True if student was updated successfully, False if student not found
        """
        if student_id not in self.students:
            print(f"Error: Student ID '{student_id}' not found!")
            return False
        
        student = self.students[student_id]
        
        if name:
            student.name = name.strip()
        
        if grade:
            if not self._is_valid_grade(grade):
                print(f"Error: Grade '{grade}' is invalid. Please use single letter (A-F).")
                return False
            student.grade = grade.upper()
        
        self.save_students()
        print(f"✓ Student '{student_id}' updated successfully!")
        return True
    
    def delete_student(self, student_id: str) -> bool:
        """
        Delete a student from the system.
        
        Args:
            student_id (str): Student ID to delete
        
        Returns:
            bool: True if student was deleted successfully, False if student not found
        """
        if student_id not in self.students:
            print(f"Error: Student ID '{student_id}' not found!")
            return False
        
        student_name = self.students[student_id].name
        del self.students[student_id]
        self.save_students()
        print(f"✓ Student '{student_name}' deleted successfully!")
        return True
    
    def get_student(self, student_id: str) -> Optional[Student]:
        """
        Get a student by ID.
        
        Args:
            student_id (str): Student ID to retrieve
        
        Returns:
            Student: Student object if found, None otherwise
        """
        return self.students.get(student_id)
    
    def list_students(self, sort_by: str = 'id') -> List[Student]:
        """
        List all students with optional sorting.
        
        Args:
            sort_by (str): 'id', 'name', or 'grade' to sort by
        
        Returns:
            List[Student]: List of all students
        """
        students_list = list(self.students.values())
        
        if sort_by == 'name':
            students_list.sort(key=lambda x: x.name.lower())
        elif sort_by == 'grade':
            students_list.sort(key=lambda x: x.grade)
        else:  # Default sort by ID
            students_list.sort(key=lambda x: x.student_id)
        
        return students_list
    
    def search_students(self, search_term: str) -> List[Student]:
        """
        Search students by name or ID.
        
        Args:
            search_term (str): Search term to match against student names or IDs
        
        Returns:
            List[Student]: List of matching students
        """
        search_term = search_term.lower()
        results = []
        
        for student in self.students.values():
            if (search_term in student.name.lower() or 
                search_term in student.student_id.lower()):
                results.append(student)
        
        return results
    
    def save_students(self) -> None:
        """Save all students to JSON file."""
        try:
            with open(self.filename, 'w') as f:
                # Convert all students to dictionaries
                students_data = {
                    'timestamp': datetime.now().isoformat(),
                    'students': [student.to_dict() for student in self.students.values()]
                }
                json.dump(students_data, f, indent=2)
        except Exception as e:
            print(f"Error saving students to file: {e}")
    
    def load_students(self) -> None:
        """Load students from JSON file."""
        if not os.path.exists(self.filename):
            print(f"Info: File '{self.filename}' not found. Starting with empty database.")
            return
        
        try:
            with open(self.filename, 'r') as f:
                data = json.load(f)
                
                # Clear current students
                self.students.clear()
                
                # Load students from file
                for student_data in data.get('students', []):
                    student = Student.from_dict(student_data)
                    self.students[student.student_id] = student
                
                print(f"✓ Loaded {len(self.students)} student(s) from '{self.filename}'")
                
        except json.JSONDecodeError:
            print(f"Warning: '{self.filename}' contains invalid JSON. Starting fresh.")
        except Exception as e:
            print(f"Error loading students from file: {e}")
    
    def get_statistics(self) -> Dict:
        """
        Get statistics about students.
        
        Returns:
            Dict: Statistics including count, grade distribution
        """
        if not self.students:
            return {'total_students': 0}
        
        grades = {}
        for student in self.students.values():
            grades[student.grade] = grades.get(student.grade, 0) + 1
        
        return {
            'total_students': len(self.students),
            'grade_distribution': grades
        }
    
    @staticmethod
    def _is_valid_grade(grade: str) -> bool:
        """
        Validate grade format.
        
        Args:
            grade (str): Grade to validate
        
        Returns:
            bool: True if grade is valid (single letter A-F)
        """
        return len(grade) == 1 and grade.upper() in 'ABCDEF'


def display_menu() -> None:
    """Display the main menu."""
    print("\n" + "=" * 50)
    print("STUDENT MANAGEMENT SYSTEM")
    print("=" * 50)
    print("1. Add Student")
    print("2. Update Student")
    print("3. Delete Student")
    print("4. View Student Details")
    print("5. List All Students")
    print("6. Search Students")
    print("7. Show Statistics")
    print("8. Exit")
    print("-" * 50)


def display_students_table(students: List[Student]) -> None:
    """Display students in a formatted table."""
    if not students:
        print("No students found.")
        return
    
    print("\n" + "=" * 70)
    print(f"{'ID':<10} {'Name':<25} {'Grade':<10}")
    print("-" * 70)
    
    for student in students:
        print(f"{student.student_id:<10} {student.name:<25} {student.grade:<10}")
    
    print("=" * 70)
    print(f"Total: {len(students)} student(s)")
    print("=" * 70)


def display_student_details(student: Student) -> None:
    """Display detailed information about a single student."""
    print("\n" + "=" * 40)
    print("STUDENT DETAILS")
    print("=" * 40)
    print(f"Student ID: {student.student_id}")
    print(f"Name:       {student.name}")
    print(f"Grade:      {student.grade}")
    print("=" * 40)


def main() -> None:
    """Main function to run the CLI application."""
    manager = StudentManager()
    
    while True:
        display_menu()
        
        try:
            choice = input("\nEnter your choice (1-8): ").strip()
            
            if choice == '1':  # Add Student
                print("\n--- ADD NEW STUDENT ---")
                student_id = input("Enter Student ID: ").strip()
                name = input("Enter Student Name: ").strip()
                grade = input("Enter Grade (A-F): ").strip().upper()
                
                if not student_id or not name or not grade:
                    print("Error: All fields are required!")
                    continue
                
                manager.add_student(student_id, name, grade)
            
            elif choice == '2':  # Update Student
                print("\n--- UPDATE STUDENT ---")
                student_id = input("Enter Student ID to update: ").strip()
                
                if student_id not in manager.students:
                    print(f"Student ID '{student_id}' not found!")
                    continue
                
                current = manager.students[student_id]
                print(f"Current: Name='{current.name}', Grade='{current.grade}'")
                
                name = input("Enter new name (press Enter to keep current): ").strip()
                grade = input("Enter new grade (press Enter to keep current): ").strip().upper()
                
                if not name and not grade:
                    print("No changes made.")
                    continue
                
                manager.update_student(student_id, 
                                      name if name else None, 
                                      grade if grade else None)
            
            elif choice == '3':  # Delete Student
                print("\n--- DELETE STUDENT ---")
                student_id = input("Enter Student ID to delete: ").strip()
                confirm = input(f"Are you sure you want to delete student '{student_id}'? (y/n): ")
                
                if confirm.lower() == 'y':
                    manager.delete_student(student_id)
            
            elif choice == '4':  # View Student Details
                print("\n--- VIEW STUDENT DETAILS ---")
                student_id = input("Enter Student ID: ").strip()
                student = manager.get_student(student_id)
                
                if student:
                    display_student_details(student)
                else:
                    print(f"Student ID '{student_id}' not found!")
            
            elif choice == '5':  # List All Students
                print("\n--- LIST ALL STUDENTS ---")
                print("Sort by:")
                print("  1. Student ID (default)")
                print("  2. Name")
                print("  3. Grade")
                
                sort_choice = input("Enter sort option (1-3): ").strip()
                
                if sort_choice == '2':
                    students = manager.list_students('name')
                elif sort_choice == '3':
                    students = manager.list_students('grade')
                else:
                    students = manager.list_students('id')
                
                display_students_table(students)
            
            elif choice == '6':  # Search Students
                print("\n--- SEARCH STUDENTS ---")
                search_term = input("Enter search term (name or ID): ").strip()
                results = manager.search_students(search_term)
                
                if results:
                    display_students_table(results)
                else:
                    print(f"No students found matching '{search_term}'")
            
            elif choice == '7':  # Show Statistics
                print("\n--- SYSTEM STATISTICS ---")
                stats = manager.get_statistics()
                
                if stats['total_students'] == 0:
                    print("No students in the system.")
                else:
                    print(f"Total Students: {stats['total_students']}")
                    print("\nGrade Distribution:")
                    print("-" * 30)
                    
                    for grade, count in sorted(stats['grade_distribution'].items()):
                        print(f"Grade {grade}: {count} student(s)")
            
            elif choice == '8':  # Exit
                print("\nThank you for using Student Management System!")
                print("Goodbye!")
                break
            
            else:
                print("Invalid choice! Please enter a number between 1-8.")
        
        except KeyboardInterrupt:
            print("\n\nProgram interrupted. Exiting...")
            break
        except Exception as e:
            print(f"\nAn error occurred: {e}")


if __name__ == "__main__":
    main()