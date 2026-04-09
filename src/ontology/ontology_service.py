from __future__ import annotations

import re
from pathlib import Path

from src.ontology.loader import _get_ontology_graph, _sparql


class OntologyService:
    """Domain-level ontology access on top of the shared loader."""

    def __init__(self, ontology_dir: str | Path | None = None) -> None:
        self.ontology_dir = Path(ontology_dir) if ontology_dir is not None else None

    def available(self) -> bool:
        return _get_ontology_graph() is not None

    def build_context(self) -> str:
        if not self.available():
            return "[ONTOLOGY: unavailable]"

        lines = ["=== ONTOLOGY CONTEXT ==="]

        for exam, course in self.list_exam_course_pairs():
            lines.append(f"  [Exam] {exam} belongs_to Course: {course}")

        for person, agent in self.list_person_agent_pairs():
            lines.append(f"  [Person] {person} hasAgent: {agent}")

        for agent, role in self.list_agent_role_pairs():
            lines.append(f"  [Role] {agent} is a: {role}")

        if len(lines) == 1:
            lines.append("  (No structured individuals found in ontology)")

        lines.append("=== END ONTOLOGY CONTEXT ===")
        return "\n".join(lines)

    def list_exam_course_pairs(self) -> list[tuple[str, str]]:
        rows = self._query(
            """
            PREFIX rdf:   <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX upper: <http://cognitwin.org/upper#>
            PREFIX coode: <http://www.co-ode.org/ontologies/ont.owl#>
            SELECT ?exam ?course WHERE {
                ?exam rdf:type upper:Exam .
                ?exam coode:activityPartOf ?course .
            }
            """
        )
        return [
            (self._local_name(row.get("exam", "")), self._local_name(row.get("course", "")))
            for row in rows
        ]

    def list_person_agent_pairs(self) -> list[tuple[str, str]]:
        rows = self._query(
            """
            PREFIX upper: <http://www.semanticweb.org/47ila/ontologies/2026/1/untitled-ontology-7/>
            SELECT ?person ?agent WHERE {
                ?person upper:hasAgent ?agent .
            }
            """
        )
        return [
            (self._local_name(row.get("person", "")), self._local_name(row.get("agent", "")))
            for row in rows
        ]

    def list_agent_role_pairs(self) -> list[tuple[str, str]]:
        rows = self._query(
            """
            PREFIX rdf:   <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX upper: <http://www.semanticweb.org/47ila/ontologies/2026/1/untitled-ontology-7/>
            SELECT ?agent ?role WHERE {
                ?agent rdf:type ?role .
                FILTER(?role IN (
                    upper:StudentAgent, upper:InstructorAgent,
                    upper:HeadOfDepartmentAgent, upper:ResearcherAgent
                ))
            }
            """
        )
        return [
            (self._local_name(row.get("agent", "")), self._local_name(row.get("role", "")))
            for row in rows
        ]

    def get_student_grade(self) -> str:
        return self._first_value(
            """
            PREFIX student: <http://cognitwin.org/student#>
            SELECT ?value WHERE {
                ?subject student:grade ?value .
            }
            LIMIT 1
            """,
            default="Grade not found",
        )

    def get_exam_date(self) -> str:
        return self._first_value(
            """
            PREFIX student: <http://cognitwin.org/student#>
            SELECT ?value WHERE {
                ?subject student:hasExamDate ?value .
            }
            LIMIT 1
            """,
            default="Exam date not found",
        )

    def get_task_status(self) -> str:
        return self._first_value(
            """
            PREFIX upper: <http://www.semanticweb.org/47ila/ontologies/2026/1/untitled-ontology-7/>
            SELECT ?value WHERE {
                ?subject upper:status ?value .
            }
            LIMIT 1
            """,
            default="Task status not found",
        )

    def get_course_name(self) -> str:
        pairs = self.list_exam_course_pairs()
        if not pairs:
            return "Course not found"
        return pairs[0][1]

    def query(self, question: str) -> str:
        normalized = (question or "").lower()

        if any(token in normalized for token in ("not", "grade", "puan")):
            return self.get_student_grade()
        if any(token in normalized for token in ("ne zaman", "tarih", "exam", "kaçta", "saat")):
            return self.get_exam_date()
        if any(token in normalized for token in ("durum", "status")):
            return self.get_task_status()
        if any(token in normalized for token in ("ders", "course")):
            return self.get_course_name()
        return "No ontology data found for this question."

    def _query(self, query: str) -> list[dict[str, str]]:
        if not self.available():
            return []
        return _sparql(query)

    def _first_value(self, query: str, *, default: str) -> str:
        rows = self._query(query)
        if not rows:
            return default
        value = str(rows[0].get("value", "")).strip()
        return value or default

    def _local_name(self, iri: str) -> str:
        text = str(iri or "")
        if "#" in text:
            return text.rsplit("#", 1)[-1]
        if "/" in text:
            return text.rsplit("/", 1)[-1]
        return re.sub(r"^\W+|\W+$", "", text) or text
