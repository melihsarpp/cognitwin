"""Unit tests for src/ontology/ontology_service.py."""

from src.ontology.ontology_service import OntologyService


def test_build_context_contains_known_exam_course_pair():
    service = OntologyService()

    context = service.build_context()

    assert "=== ONTOLOGY CONTEXT ===" in context
    assert "midterm1 belongs_to Course: CS101" in context


def test_exam_course_pairs_include_midterm1_cs101():
    service = OntologyService()

    assert ("midterm1", "CS101") in service.list_exam_course_pairs()


def test_missing_grade_returns_graceful_fallback():
    service = OntologyService()

    assert service.get_student_grade() == "Grade not found"


def test_missing_exam_date_returns_graceful_fallback():
    service = OntologyService()

    assert service.get_exam_date() == "Exam date not found"


def test_missing_task_status_returns_graceful_fallback():
    service = OntologyService()

    assert service.get_task_status() == "Task status not found"
