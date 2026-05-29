import re
from typing import Tuple, List

def normalize(text: str) -> str:
    return re.sub(r'\s+', ' ', text.strip().lower())

def convert_question_to_sql(question: str) -> Tuple[str, List[str]]:
    """Convert a natural language question into a safe SELECT query."""
    text = normalize(question)

    # 1. How many students enrolled in <course> courses in <year>?
    match = re.search(
        r'how many students enrolled in (?P<course>.+?) courses? in (?P<year>\d{4})',
        text,
    )
    if match:
        course_name = match.group('course').strip()
        year = match.group('year')
        sql = (
            'SELECT COUNT(DISTINCT students.id) AS student_count '
            'FROM students '
            'JOIN enrollments ON enrollments.student_id = students.id '
            'JOIN courses ON enrollments.course_id = courses.id '
            'WHERE LOWER(courses.name) LIKE ? '
            'AND strftime("%Y", enrollments.enrolled_at) = ?'
        )
        return sql, [f'%{course_name}%', year]

    # 2. List students enrolled in <course> courses
    match = re.search(
        r'list students enrolled in (?P<course>.+?) courses?',
        text,
    )
    if match:
        course_name = match.group('course').strip()
        sql = (
            'SELECT students.id, students.name, students.grade, students.created_at '
            'FROM students '
            'JOIN enrollments ON enrollments.student_id = students.id '
            'JOIN courses ON enrollments.course_id = courses.id '
            'WHERE LOWER(courses.name) LIKE ?'
        )
        return sql, [f'%{course_name}%']

    # 3. List courses in category <category>
    match = re.search(r'list courses in category (?P<category>.+)', text)
    if match:
        category = match.group('category').strip()
        sql = 'SELECT id, name, category FROM courses WHERE LOWER(category) = ?'
        return sql, [category]

    # 4. How many courses are in <category>
    match = re.search(r'how many courses are in (?P<category>.+)', text)
    if match:
        category = match.group('category').strip()
        sql = 'SELECT COUNT(*) AS course_count FROM courses WHERE LOWER(category) = ?'
        return sql, [category]

    raise ValueError(
        'Unsupported question. Please ensure the question matches one of the supported patterns.'
    )
