"""Schedule search, conflict diagnostics, and recommendation cards."""

import flet as ft

import theme
from components.planner_cards import planner_card
from schedule_models import format_time
from state import AppState


def plans_content(state: AppState) -> list[ft.Control]:
    result = state.result
    controls: list[ft.Control] = [
        ft.Row(spacing=theme.Space.M, controls=[
            ft.Icon(ft.Icons.SCHEDULE, color=theme.Palette.ACCENT),
            ft.Column(expand=True, tight=True, spacing=theme.Space.XS, controls=[
                ft.Text("Recommended schedules", theme_style=theme.Text.TITLE),
                ft.Text("Ranked by units, campus days, then idle gap.",
                        theme_style=theme.Text.BODY, color=theme.Palette.MUTED),
            ]),
        ]),
        planner_card(ft.Column(spacing=theme.Space.S, controls=[
            ft.Text("Ready to compare your options?", theme_style=theme.Text.TITLE),
            ft.Text(
                "Each saved section is checked against blocked time. Conflicting options stay in your course list but are excluded from plans.",
                theme_style=theme.Text.LABEL, color=theme.Palette.MUTED,
            ),
            ft.Row(alignment=ft.MainAxisAlignment.END, controls=[
                ft.FilledButton("Generate schedules", icon=ft.Icons.AUTO_AWESOME,
                                on_click=state.generate),
            ]),
        ])),
    ]
    stats = "Run the search to see how many states and candidates were evaluated."
    if result.states_processed:
        stats = (
            f"Search processed {result.states_processed:,} states and evaluated "
            f"{result.complete_candidates:,} complete candidates. · Pruned: "
            f"{result.full_section_rejections:,} full, {result.conflict_rejections:,} conflicts, "
            f"{result.unit_cap_rejections:,} over cap."
        )
    controls.append(planner_card(ft.Text(stats, theme_style=theme.Text.BODY,
                                         color=theme.Palette.MUTED), tint=True))
    if result.conflict_details:
        controls.append(planner_card(ft.Column(spacing=theme.Space.S, controls=[
            ft.Text("Conflicting choices excluded", theme_style=theme.Text.TITLE),
            *[ft.Text(detail, theme_style=theme.Text.LABEL,
                      color=theme.Palette.MUTED) for detail in result.conflict_details],
        ]), tint=True))
    if result.error:
        controls.append(planner_card(ft.Text(result.error, color=theme.Palette.ERROR)))
    for index, recommendation in enumerate(result.recommendations, start=1):
        chosen = {code for code, _section in recommendation.state.selected_sections}
        rows: list[ft.Control] = [
            ft.Text(f"Option {index} · {recommendation.state.units}/{state.engine.max_units} units",
                    theme_style=theme.Text.TITLE),
            ft.Text(f"{recommendation.campus_days} campus days · "
                    f"{recommendation.idle_gap_minutes} idle minutes",
                    theme_style=theme.Text.LABEL, color=theme.Palette.MUTED),
        ]
        for code, section in recommendation.state.selected_sections:
            meetings = " · ".join(
                f"{meeting.day} {format_time(meeting.start_minute)}–{format_time(meeting.end_minute)}"
                for meeting in section.meetings
            )
            rows.append(ft.Container(
                padding=theme.Space.M,
                bgcolor=theme.Palette.CANVAS,
                border_radius=ft.BorderRadius.all(theme.Radius.M),
                content=ft.Text(f"{code} · {section.identifier}: {meetings}"),
            ))
        omitted = [code for code in state.engine.subjects if code not in chosen]
        rows.append(ft.Text("Not included: " + (", ".join(omitted) if omitted else "None"),
                            theme_style=theme.Text.LABEL, color=theme.Palette.MUTED))
        controls.append(planner_card(ft.Column(spacing=theme.Space.S, controls=rows)))
    if not result.recommendations and not result.error:
        controls.append(planner_card(ft.Column(
            tight=True,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=theme.Space.S,
            controls=[
                ft.Icon(ft.Icons.CALENDAR_MONTH, color=theme.Palette.ACCENT),
                ft.Text("Your schedule options will appear here", theme_style=theme.Text.TITLE,
                        text_align=ft.TextAlign.CENTER),
                ft.Text("Add your courses and constraints, then generate recommendations.",
                        theme_style=theme.Text.LABEL, color=theme.Palette.MUTED,
                        text_align=ft.TextAlign.CENTER),
            ],
        )))
    return controls


def about_content() -> list[ft.Control]:
    sections = [
        ("Core structures", "A linked FIFO Queue expands schedule states level by level. A custom unbalanced BST stores blocked times and selected class meetings. A dictionary keyed by subject code keeps subject details together."),
        ("Search and ranking", "Pinned subjects are placed first and never skipped. BFS prunes full sections, conflicts, and unit-cap violations. Complete schedules rank by highest units, fewest campus days, least idle gap, then discovery order."),
        ("Scope", "One student profile per session; in-memory only. No database, network, login, room conflict checks, prerequisites, or enrollment integration."),
    ]
    return [
        ft.Row(spacing=theme.Space.M, controls=[
            ft.Icon(ft.Icons.INFO, color=theme.Palette.ACCENT),
            ft.Column(expand=True, tight=True, spacing=theme.Space.XS, controls=[
                ft.Text("How SchedEase works", theme_style=theme.Text.TITLE),
                ft.Text("The algorithms and constraints behind your recommendations.",
                        theme_style=theme.Text.BODY, color=theme.Palette.MUTED),
            ]),
        ]),
        *[
            planner_card(ft.Column(spacing=theme.Space.S, controls=[
                ft.Text(title, theme_style=theme.Text.TITLE),
                ft.Text(description, theme_style=theme.Text.BODY,
                        color=theme.Palette.MUTED),
            ]))
            for title, description in sections
        ],
    ]
