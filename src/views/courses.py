"""Subject details, available-section form, and course list."""

from dataclasses import dataclass, replace

import flet as ft

import theme
from components.planner_cards import planner_card, planner_dropdown, planner_field
from schedule_models import DAYS, SchedulingError, format_time
from schedule_validation import validate_meeting
from state import AppState


@dataclass(frozen=True)
class CourseDraft:
    code: str = ""
    title: str = ""
    units: str = "3"
    section: str = ""
    slots: str = ""
    day: str = "Monday"
    start: str = "09:00"
    end: str = "12:00"
    meetings: tuple[tuple[str, str, str], ...] = ()


@ft.component
def UnitLimitForm(state: AppState):
    value, set_value = ft.use_state(str(state.engine.max_units))

    def save():
        try:
            state.set_max_units(value)
            state.message(f"Maximum units set to {state.engine.max_units}.")
        except SchedulingError as exc:
            state.message(str(exc), error=True)

    return ft.Row(wrap=True, spacing=theme.Space.S, controls=[
        planner_field("Maximum units", value=value, keyboard_type=ft.KeyboardType.NUMBER,
                      on_change=lambda e: set_value(e.control.value)),
        ft.FilledButton("Save limit", icon=ft.Icons.SAVE, on_click=save),
    ])


@ft.component
def CourseForm(state: AppState, draft: CourseDraft, set_draft):

    def edit(**changes):
        set_draft(lambda current: replace(current, **changes))

    def add_meeting():
        try:
            meeting = validate_meeting(
                draft.day, draft.start, draft.end, draft.code or "COURSE",
                draft.title or "Course", draft.section or "Section",
            )
            blocked = state.engine.base_tree.find_overlap(meeting)
            if blocked is not None:
                raise SchedulingError(
                    f"This meeting overlaps blocked time '{blocked.reason}' on "
                    f"{blocked.day} {blocked.start}–{blocked.end}."
                )
            edit(meetings=draft.meetings + ((meeting.day, meeting.start, meeting.end),))
        except SchedulingError as exc:
            state.message(str(exc), error=True)

    def save_section():
        try:
            state.add_section(
                draft.code, draft.title, draft.units, draft.section, draft.slots,
                list(draft.meetings),
            )
            state.message(f"Saved {draft.code.strip().upper()} · section {draft.section.strip()}.")
            edit(section="", slots="", meetings=())
        except SchedulingError as exc:
            state.message(str(exc), error=True)

    def remove_meeting(index: int):
        edit(meetings=tuple(
            meeting for meeting_index, meeting in enumerate(draft.meetings)
            if meeting_index != index
        ))

    meeting_rows = [
        ft.Container(
            padding=ft.Padding.only(
                left=theme.Space.M, right=theme.Space.S,
                top=theme.Space.XS, bottom=theme.Space.XS,
            ),
            bgcolor=theme.Palette.CANVAS,
            border_radius=ft.BorderRadius.all(theme.Radius.M),
            content=ft.Row(spacing=theme.Space.S, controls=[
                ft.Text(
                    f"{day} · {format_time(int(start[:2]) * 60 + int(start[3:]))}–"
                    f"{format_time(int(end[:2]) * 60 + int(end[3:]))}",
                    theme_style=theme.Text.LABEL,
                    expand=True,
                ),
                ft.IconButton(
                    ft.Icons.DELETE_OUTLINE,
                    tooltip="Remove meeting time",
                    icon_color=theme.Palette.ERROR,
                    on_click=lambda e, index=index: remove_meeting(index),
                ),
            ]),
        )
        for index, (day, start, end) in enumerate(draft.meetings)
    ]
    return planner_card(ft.Column(
        spacing=theme.Space.M,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        controls=[
            ft.Text("Course details", theme_style=theme.Text.TITLE),
            planner_field("Subject code", value=draft.code, hint_text="e.g. CPEN65",
                          on_change=lambda e: edit(code=e.control.value)),
            planner_field("Course title", value=draft.title, hint_text="e.g. Data Structures",
                          on_change=lambda e: edit(title=e.control.value)),
            planner_field("Academic units", value=draft.units, keyboard_type=ft.KeyboardType.NUMBER,
                          on_change=lambda e: edit(units=e.control.value)),
            planner_field("Section ID (one option)", value=draft.section, hint_text="e.g. 2-1",
                          on_change=lambda e: edit(section=e.control.value)),
            planner_field("Open slots", value=draft.slots, keyboard_type=ft.KeyboardType.NUMBER,
                          on_change=lambda e: edit(slots=e.control.value)),
            ft.Divider(color=theme.Palette.BORDER),
            ft.Text("Add an available section option", theme_style=theme.Text.TITLE),
            ft.Text(
                "Meeting times that overlap blocked periods can’t be added or saved. Overlapping section choices are allowed.",
                theme_style=theme.Text.LABEL,
                color=theme.Palette.MUTED,
            ),
            planner_dropdown(
                "Day", draft.day,
                [ft.DropdownOption(text=day) for day in DAYS],
                lambda e: edit(day=e.control.value),
            ),
            ft.Row(spacing=theme.Space.S, controls=[
                planner_field("Start time", value=draft.start,
                              on_change=lambda e: edit(start=e.control.value), expand=True),
                planner_field("End time", value=draft.end,
                              on_change=lambda e: edit(end=e.control.value), expand=True),
            ]),
            ft.Row(wrap=True, spacing=theme.Space.S, controls=[
                ft.OutlinedButton("Add meeting time", icon=ft.Icons.ADD, on_click=add_meeting),
                ft.FilledButton("Save section option", icon=ft.Icons.SAVE, on_click=save_section),
            ]),
            *meeting_rows,
        ],
    ))


@ft.component
def CourseList(state: AppState):
    if not state.engine.subjects:
        content = ft.Text("No subjects yet. Save your first section option above.",
                          color=theme.Palette.MUTED)
    else:
        rows = []
        for subject in state.subjects:
            section_rows = []
            for section in subject.sections:
                meeting_summary = " · ".join(
                    f"{meeting.day[:3]} {format_time(meeting.start_minute)}–"
                    f"{format_time(meeting.end_minute)}"
                    for meeting in section.meetings
                )
                section_rows.append(ft.Container(
                    padding=ft.Padding.only(
                        left=theme.Space.M, right=theme.Space.XS,
                        top=theme.Space.XS, bottom=theme.Space.XS,
                    ),
                    bgcolor=ft.Colors.WHITE,
                    border_radius=ft.BorderRadius.all(theme.Radius.S),
                    content=ft.Row(spacing=theme.Space.S, controls=[
                        ft.Column(expand=True, tight=True, spacing=theme.Space.XS, controls=[
                            ft.Text(
                                f"Section {section.identifier} · {section.slots_left} open",
                                theme_style=theme.Text.LABEL,
                            ),
                            ft.Text(
                                meeting_summary or "No meeting times",
                                theme_style=theme.Text.LABEL,
                                color=theme.Palette.MUTED,
                            ),
                        ]),
                        ft.IconButton(
                            ft.Icons.DELETE_OUTLINE,
                            tooltip=f"Delete section {section.identifier}",
                            icon_color=theme.Palette.ERROR,
                            on_click=lambda e, code=subject.code, section_id=section.identifier:
                                _remove_section(state, code, section_id),
                        ),
                    ]),
                ))
            rows.append(ft.Container(
                padding=theme.Space.M,
                bgcolor=theme.Palette.CANVAS,
                border_radius=ft.BorderRadius.all(theme.Radius.M),
                content=ft.Column(spacing=theme.Space.S, controls=[
                    ft.Text(f"{subject.code} · {subject.units} units", theme_style=theme.Text.TITLE),
                    ft.Text(subject.title, color=theme.Palette.MUTED),
                    *section_rows,
                    ft.Checkbox(label="Pinned", value=subject.pinned,
                                on_change=lambda e, code=subject.code: _pin(
                                    state, code, bool(e.control.value)
                                )),
                ]),
            ))
        content = ft.Column(spacing=theme.Space.S, controls=rows)
    return planner_card(ft.Column(spacing=theme.Space.M, controls=[
        ft.Text("Saved subjects", theme_style=theme.Text.TITLE), content
    ]))


def _remove_section(state: AppState, code: str, section_id: str):
    try:
        subject_removed = state.remove_section(code, section_id)
        if subject_removed:
            state.message(f"Removed section {section_id}; {code} had no sections left and was removed.")
        else:
            state.message(f"Removed section {section_id} from {code}.")
    except SchedulingError as exc:
        state.message(str(exc), error=True)


def _pin(state: AppState, code: str, value: bool):
    try:
        state.set_pinned(code, value)
        state.message(f"{code} {'pinned' if value else 'unpinned'}.")
    except SchedulingError as exc:
        state.message(str(exc), error=True)
