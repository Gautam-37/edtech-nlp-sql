import pytest
from app.nlp_to_sql import convert_question_to_sql

def test_convert_question_to_sql_count_students():
    query = "How many students enrolled in Python courses in 2024?"
    sql, params = convert_question_to_sql(query)
    assert "COUNT(DISTINCT students.id)" in sql
    assert params == ["%python%", "2024"]

def test_convert_question_to_sql_list_students():
    query = "List students enrolled in Python courses"
    sql, params = convert_question_to_sql(query)
    assert "SELECT students.id, students.name, students.grade, students.created_at" in sql
    assert params == ["%python%"]

def test_convert_question_to_sql_list_courses():
    query = "List courses in category Programming"
    sql, params = convert_question_to_sql(query)
    assert "SELECT id, name, category FROM courses" in sql
    assert params == ["programming"]

def test_convert_question_to_sql_count_courses():
    query = "How many courses are in AI"
    sql, params = convert_question_to_sql(query)
    assert "SELECT COUNT(*) AS course_count FROM courses" in sql
    assert params == ["ai"]

def test_unsupported_question():
    with pytest.raises(ValueError, match="Unsupported question"):
        convert_question_to_sql("What is the meaning of life?")