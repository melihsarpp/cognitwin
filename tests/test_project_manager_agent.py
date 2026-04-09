"""Unit tests for src/agents/project_manager_agent.py."""

from src.agents.project_manager_agent import ProjectManagerAgent


def test_extract_tasks_finds_action_lines():
    agent = ProjectManagerAgent()

    tasks = agent.extract_tasks(
        "- Finalize ontology integration\n- Review docs\n- Random note"
    )

    assert "Finalize ontology integration" in tasks
    assert "Review docs" in tasks


def test_assign_priority_marks_deadline_as_high():
    agent = ProjectManagerAgent()

    assert agent.assign_priority("Finalize milestone before deadline") == "High"


def test_build_timeline_splits_tasks_across_weeks():
    agent = ProjectManagerAgent()

    timeline = agent.build_timeline(["a", "b", "c", "d"])

    assert timeline["Week 1"] == ["a", "b"]
    assert timeline["Week 2"] == ["c", "d"]


def test_process_meeting_note_returns_expected_sections():
    agent = ProjectManagerAgent()

    result = agent.process_meeting_note(
        "Finalize integration. Build tests. Review demo."
    )

    assert set(result) == {"tasks", "timeline", "risks", "milestones", "status_report"}
    assert result["tasks"]
    assert result["milestones"]
    assert isinstance(result["status_report"], str)
