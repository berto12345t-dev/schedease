"""Session state and actions for the SchedEase planner."""

import flet as ft

from schedule_models import GenerationResult, SchedulingError, Subject
from scheduler import ScheduleEngine


@ft.observable
class AppState:
    def __init__(self):
        self.engine = ScheduleEngine()
        self.result = GenerationResult()
        self.notice = ""
        self.notice_is_error = False
        self.revision = 0

    @property
    def subjects(self) -> list[Subject]:
        return list(self.engine.subjects.values())

    def message(self, text: str, *, error: bool = False) -> None:
        self.notice = text
        self.notice_is_error = error
        self.revision += 1

    def clear_notice(self) -> None:
        self.notice = ""
        self.notice_is_error = False
        self.revision += 1

    def add_section(self, code, title, units, section, slots, meetings):
        # Deliberately does not compare class meetings with blocked periods here.
        # A class section remains part of the catalog even when it is inconvenient.
        subject = self.engine.add_section(code, title, units, section, slots, meetings)
        self.revision += 1
        return subject

    def add_blocked(self, day, start, end, reason):
        meeting = self.engine.add_blocked_period(day, start, end, reason)
        self.revision += 1
        return meeting

    def remove_section(self, code: str, section: str) -> bool:
        subject_removed = self.engine.remove_section(code, section)
        self.revision += 1
        return subject_removed

    def remove_blocked(self, key: int) -> None:
        self.engine.remove_blocked_period(key)
        self.revision += 1

    def set_pinned(self, code: str, value: bool) -> None:
        self.engine.set_pinned(code, value)
        self.revision += 1

    def set_max_units(self, value: str) -> None:
        self.engine.set_max_units(value)
        self.revision += 1

    def generate(self) -> GenerationResult:
        self.result = self.engine.generate()
        self.revision += 1
        return self.result


StateContext = ft.create_context(None)
