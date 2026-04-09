from __future__ import annotations


class ProjectManagerAgent:
    """Role-local planning helper adapted from the legacy PM logic."""

    def __init__(self) -> None:
        self.priority_keywords = {
            "High": ["urgent", "critical", "must", "finalize", "deadline", "integration", "resolve"],
            "Medium": ["prepare", "develop", "design", "build", "create"],
            "Low": ["review", "check", "document", "refine"],
        }

    def extract_tasks(self, meeting_note: str) -> list[str]:
        text = (meeting_note or "").strip()
        lines = [line.strip(" -•\t") for line in text.splitlines() if line.strip()]
        tasks: list[str] = []

        for line in lines:
            lowered = line.lower()
            if any(
                word in lowered
                for word in [
                    "finalize",
                    "develop",
                    "prepare",
                    "resolve",
                    "design",
                    "build",
                    "check",
                    "integrate",
                    "create",
                    "review",
                ]
            ):
                tasks.append(line)

        if not tasks and text:
            sentences = [segment.strip() for segment in text.replace("\n", " ").split(".") if segment.strip()]
            tasks.extend(sentence for sentence in sentences if len(sentence) > 8)

        return tasks

    def assign_priority(self, task: str) -> str:
        lowered = (task or "").lower()
        for priority, keywords in self.priority_keywords.items():
            if any(keyword in lowered for keyword in keywords):
                return priority
        return "Medium"

    def assign_owner(self, index: int) -> str:
        owners = ["Backend Dev", "Frontend Dev", "QA Engineer", "DevOps"]
        return owners[index % len(owners)]

    def build_timeline(self, tasks: list[str]) -> dict[str, list[str]]:
        timeline = {"Week 1": [], "Week 2": []}
        midpoint = max(1, len(tasks) // 2)

        for index, task in enumerate(tasks):
            key = "Week 1" if index < midpoint else "Week 2"
            timeline[key].append(task)

        return timeline

    def identify_risks(self, tasks: list[str]) -> list[dict[str, str]]:
        risks: list[dict[str, str]] = []
        joined = " ".join(tasks).lower()

        if "integration" in joined:
            risks.append({"risk": "Integration may take longer than expected.", "severity": "High"})
        if "finalize" in joined or "deadline" in joined:
            risks.append({"risk": "Tight deadlines may reduce testing and review time.", "severity": "High"})
        if len(tasks) >= 4:
            risks.append({"risk": "Too many parallel tasks may create workload pressure.", "severity": "Medium"})
        if "demo" in joined:
            risks.append({"risk": "Demo preparation may slip if core tasks are delayed.", "severity": "Medium"})

        if not risks:
            risks.append({"risk": "Requirements may change during implementation.", "severity": "Low"})

        return risks

    def generate_milestones(self) -> list[str]:
        return [
            "M1: Planning completed",
            "M2: Core development completed",
            "M3: Testing and demo ready",
        ]

    def generate_status_report(
        self,
        tasks: list[str],
        timeline: dict[str, list[str]],
        risks: list[dict[str, str]],
    ) -> str:
        total_tasks = len(tasks)
        week1_count = len(timeline["Week 1"])
        week2_count = len(timeline["Week 2"])
        high_risks = [risk for risk in risks if risk["severity"] == "High"]

        report = [
            f"The project currently has {total_tasks} identified tasks.",
            f"{week1_count} tasks are planned for Week 1 and {week2_count} tasks for Week 2.",
            "The current focus should be on high-priority implementation items first.",
            f"{len(risks)} main risk(s) have been identified, including {len(high_risks)} high-severity risk(s).",
            "Overall status: Project is in planning/early execution stage.",
        ]
        return " ".join(report)

    def process_meeting_note(self, meeting_note: str) -> dict[str, object]:
        tasks = self.extract_tasks(meeting_note)
        structured_tasks = [
            {
                "task": task,
                "priority": self.assign_priority(task),
                "owner": self.assign_owner(index),
            }
            for index, task in enumerate(tasks)
        ]

        timeline = self.build_timeline([item["task"] for item in structured_tasks])
        risks = self.identify_risks([item["task"] for item in structured_tasks])
        milestones = self.generate_milestones()
        status_report = self.generate_status_report(
            [item["task"] for item in structured_tasks],
            timeline,
            risks,
        )

        return {
            "tasks": structured_tasks,
            "timeline": timeline,
            "risks": risks,
            "milestones": milestones,
            "status_report": status_report,
        }
