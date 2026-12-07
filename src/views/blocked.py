"""Blocked-time entry and list."""

import flet as ft

import theme
from components.planner_cards import planner_card, planner_dropdown, planner_field
from schedule_models import DAYS, SchedulingError, format_time
from state import AppState


@ft.component
def BlockedForm(state: AppState):
    day, set_day = ft.use_state("Monday")
    start, set_start = ft.use_state("09:00")
    end, set_end = ft.use_state("10:00")
    reason, set_reason = ft.use_state("")

    def save():
        try:
            meeting = state.add_blocked(day, start, end, reason)
            state.message(f"Blocked period added for {meeting.day}, {meeting.start}–{meeting.end}.")
        except SchedulingError as exc:
            state.message(str(exc), error=True)

    return planner_card(ft.Column(
        spacing=theme.Space.M,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        controls=[
            ft.Text("When are you unavailable?", theme_style=theme.Text.TITLE),
            ft.Text("Blocked periods are treated as occupied time by the conflict checker.",
                    theme_style=theme.Text.LABEL, color=theme.Palette.MUTED),
            planner_dropdown("Day", day, [ft.DropdownOption(text=item) for item in DAYS],
                             lambda e: set_day(e.control.value)),
            ft.Row(spacing=theme.Space.S, controls=[
                planner_field("Start time", value=start,
                              on_change=lambda e: set_start(e.control.value), expand=True),
                planner_field("End time", value=end,
                              on_change=lambda e: set_end(e.control.value), expand=True),
            ]),
            planner_field("What is this time for?", value=reason,
                          hint_text="Work, commute, personal",
                          on_change=lambda e: set_reason(e.control.value)),
            ft.FilledButton("Add blocked time", icon=ft.Icons.EVENT_BUSY, on_click=save),
        ],
    ))


@ft.component
def BlockedList(state: AppState):
    nodes = [node for node in state.engine.base_tree.iter_inorder() if node.blocked]
    controls = [ft.Text("No blocked periods have been added.", color=theme.Palette.MUTED)]
    if nodes:
        controls = [
            ft.Container(
                padding=theme.Space.M,
                bgcolor=theme.Palette.CANVAS,
                border_radius=ft.BorderRadius.all(theme.Radius.M),
                content=ft.Row(spacing=theme.Space.M, controls=[
                    ft.Icon(ft.Icons.EVENT_BUSY, color=theme.Palette.ACCENT),
                    ft.Column(expand=True, tight=True, spacing=theme.Space.XS, controls=[
                        ft.Text(
                            f"{node.day} · {format_time(node.key % 1440)}–"
                            f"{format_time(node.end_abs % 1440)}",
                            theme_style=theme.Text.TITLE,
                        ),
                        ft.Text(node.reason, theme_style=theme.Text.LABEL,
                                color=theme.Palette.MUTED),
                    ]),
                    ft.IconButton(
                        ft.Icons.DELETE_OUTLINE,
                        tooltip="Delete blocked period",
                        icon_color=theme.Palette.ERROR,
                        on_click=lambda e, key=node.key: _remove_blocked(state, key),
                    ),
                ]),
            )
            for node in nodes
        ]
    return planner_card(ft.Column(spacing=theme.Space.M, controls=[
        ft.Text("Blocked periods", theme_style=theme.Text.TITLE), *controls
    ]))


def _remove_blocked(state: AppState, key: int):
    try:
        state.remove_blocked(key)
        state.message("Blocked period deleted.")
    except SchedulingError as exc:
        state.message(str(exc), error=True)
