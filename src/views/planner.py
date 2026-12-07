"""Branded planner shell, navigation, and overview."""

import flet as ft

import theme
from components.planner_cards import planner_card
from components.planner_drawer import PlannerDrawer
from components.screen import Screen
from state import AppState, StateContext
from views.blocked import BlockedForm, BlockedList
from views.courses import CourseDraft, CourseForm, CourseList, UnitLimitForm
from views.recommendations import about_content, plans_content

TABS = ["Overview", "Subjects", "Blocked time", "Recommendations", "About"]


@ft.component
def PlannerScreen():
    state: AppState = ft.use_context(StateContext)
    _revision = state.revision
    current_tab, set_tab = ft.use_state("Overview")
    sidebar_open, set_sidebar_open = ft.use_state(False)
    course_draft, set_course_draft = ft.use_state(CourseDraft)

    def choose_destination(destination: str):
        set_tab(destination)
        set_sidebar_open(False)

    title = ft.Column(tight=True, spacing=0, controls=[
        ft.Text("SCHEDEASE", theme_style=theme.Text.LABEL, color=theme.Palette.BORDER),
        ft.Text(current_tab, theme_style=theme.Text.TITLE, color=ft.Colors.WHITE),
    ])
    actions = [ft.Container(
        padding=theme.Space.S,
        bgcolor=ft.Colors.with_opacity(0.16, ft.Colors.WHITE),
        border_radius=ft.BorderRadius.all(theme.Radius.M),
        content=ft.Icon(ft.Icons.CALENDAR_MONTH, color=ft.Colors.WHITE),
    )]
    ft.use_dialog(
        ft.AlertDialog(
            modal=True,
            icon=ft.Icon(ft.Icons.WARNING, color=theme.Palette.ERROR),
            title=ft.Text("Please check this entry"),
            content=ft.Text(state.notice),
            actions=[ft.TextButton("Got it", on_click=state.clear_notice)],
            on_dismiss=state.clear_notice,
        )
        if state.notice and state.notice_is_error
        else None
    )
    show_success = bool(state.notice and not state.notice_is_error)
    body_controls: list[ft.Control] = [ft.Container(
        padding=ft.Padding.symmetric(horizontal=theme.Space.M, vertical=theme.Space.S)
        if show_success else 0,
        bgcolor=theme.Palette.CANVAS if show_success else ft.Colors.TRANSPARENT,
        border=ft.Border.all(1, theme.Palette.BORDER) if show_success else None,
        border_radius=ft.BorderRadius.all(theme.Radius.M),
        content=ft.Text(
            state.notice,
            color=theme.Palette.ACCENT,
            theme_style=theme.Text.LABEL,
        ) if show_success else None,
    )]

    if current_tab == "Overview":
        body_controls.extend(_overview(state, set_tab))
    elif current_tab == "Subjects":
        body_controls.extend([
            CourseForm(state, course_draft, set_course_draft),
            CourseList(state),
        ])
    elif current_tab == "Blocked time":
        body_controls.extend(_blocked_screen(state))
    elif current_tab == "Recommendations":
        body_controls.extend(plans_content(state))
    else:
        body_controls.extend(about_content())

    return Screen(
        title,
        tab="/",
        leading=ft.IconButton(
            ft.Icons.MENU,
            icon_color=ft.Colors.WHITE,
            tooltip="Open navigation",
            on_click=lambda: set_sidebar_open(True),
        ),
        actions=actions,
        body=ft.Stack(
            expand=True,
            controls=[
                ft.Column(
                    expand=True,
                    scroll=ft.ScrollMode.AUTO,
                    spacing=theme.Space.L,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                    controls=body_controls,
                ),
                PlannerDrawer(
                    opened=sidebar_open,
                    selected=current_tab,
                    on_close=lambda: set_sidebar_open(False),
                    on_select=choose_destination,
                ),
            ],
        ),
    )


def _overview(state: AppState, set_tab) -> list[ft.Control]:
    blocked_count = sum(node.blocked for node in state.engine.base_tree.iter_inorder())
    hero = planner_card(ft.Row(
        spacing=theme.Space.M,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Column(expand=True, tight=True, spacing=theme.Space.S, controls=[
                ft.Text("PLAN WITH CONFIDENCE", theme_style=theme.Text.LABEL,
                        color=theme.Palette.BORDER),
                ft.Text("A better week starts here.", theme_style=theme.Text.TITLE,
                        color=ft.Colors.WHITE),
                ft.Text("Build a schedule that fits your life.",
                        color=ft.Colors.WHITE, theme_style=theme.Text.LABEL),
                ft.TextButton(
                    "Add a subject", icon=ft.Icons.ADD,
                    style=ft.ButtonStyle(color=ft.Colors.WHITE, padding=0),
                    on_click=lambda: set_tab("Subjects"),
                ),
            ]),
            _calendar_art(),
        ],
    ), tint=False)
    hero.bgcolor = theme.Palette.ACCENT
    hero.border = None

    kpis = ft.ResponsiveRow(
        spacing=theme.Space.M,
        run_spacing=theme.Space.M,
        controls=[
            _kpi("Unit cap", str(state.engine.max_units), ft.Icons.BAR_CHART),
            _kpi("Subjects", str(len(state.engine.subjects)), ft.Icons.SCHOOL),
            _kpi("Pinned", str(sum(subject.pinned for subject in state.subjects)), ft.Icons.PUSH_PIN),
            _kpi("Blocked periods", str(blocked_count), ft.Icons.EVENT_BUSY),
        ],
    )
    best_fit = planner_card(ft.Row(spacing=theme.Space.M, controls=[
        ft.Container(
            width=42, height=42, alignment=ft.Alignment.CENTER,
            bgcolor=theme.Palette.CANVAS,
            border_radius=ft.BorderRadius.all(theme.Radius.M),
            content=ft.Icon(ft.Icons.EVENT_AVAILABLE, color=theme.Palette.ACCENT),
        ),
        ft.Column(expand=True, tight=True, spacing=theme.Space.XS, controls=[
            ft.Text("Find your best fit", theme_style=theme.Text.TITLE),
            ft.Text("Compare up to three schedules", theme_style=theme.Text.LABEL,
                    color=theme.Palette.MUTED),
        ]),
        ft.IconButton(ft.Icons.ARROW_FORWARD, icon_color=theme.Palette.ACCENT,
                      tooltip="View recommendations", on_click=lambda: set_tab("Recommendations")),
    ]))
    return [
        hero,
        ft.Row(controls=[
            ft.Text("Your planning snapshot", theme_style=theme.Text.TITLE, expand=True),
            ft.Text("THIS SESSION", theme_style=theme.Text.LABEL, color=theme.Palette.MUTED),
        ]),
        kpis,
        best_fit,
        planner_card(ft.Column(spacing=theme.Space.M, controls=[
            ft.Text("Academic unit limit", theme_style=theme.Text.TITLE),
            ft.Text("Set the maximum units allowed for this semester.",
                    theme_style=theme.Text.LABEL, color=theme.Palette.MUTED),
            UnitLimitForm(state),
        ])),
    ]


def _calendar_art() -> ft.Container:
    rows = [
        (theme.Palette.CANVAS, theme.Palette.ACCENT_SOFT, theme.Palette.CANVAS),
        (theme.Palette.ACCENT_MID, theme.Palette.CANVAS, theme.Palette.HIGHLIGHT),
        (theme.Palette.CANVAS, theme.Palette.LAVENDER, theme.Palette.CANVAS),
    ]
    return ft.Container(
        padding=theme.Space.S,
        bgcolor=ft.Colors.WHITE,
        border_radius=ft.BorderRadius.all(theme.Radius.M),
        content=ft.Column(tight=True, spacing=theme.Space.XS, controls=[
            ft.Container(height=theme.Space.S, bgcolor=theme.Palette.ACCENT_MID,
                         border_radius=ft.BorderRadius.all(theme.Radius.S)),
            *[ft.Row(spacing=theme.Space.XS, controls=[
                ft.Container(width=theme.Space.L, height=theme.Space.M,
                             bgcolor=color, border_radius=ft.BorderRadius.all(theme.Radius.S))
                for color in row
            ]) for row in rows],
        ]),
    )


def _kpi(label: str, value: str, icon) -> ft.Container:
    return ft.Container(
        col={"xs": 6, "md": 3},
        padding=theme.Space.M,
        bgcolor=ft.Colors.WHITE,
        border=ft.Border.all(1, theme.Palette.BORDER),
        border_radius=ft.BorderRadius.all(theme.Radius.L),
        content=ft.Column(tight=True, spacing=theme.Space.S, controls=[
            ft.Container(
                width=theme.Space.XL, height=theme.Space.XL,
                alignment=ft.Alignment.CENTER,
                bgcolor=theme.Palette.CANVAS,
                border_radius=ft.BorderRadius.all(theme.Radius.S),
                content=ft.Icon(icon, size=theme.Space.M, color=theme.Palette.ACCENT),
            ),
            ft.Text(value, theme_style=theme.Text.TITLE),
            ft.Text(label, theme_style=theme.Text.LABEL, color=theme.Palette.MUTED),
        ]),
    )


def _blocked_screen(state: AppState) -> list[ft.Control]:
    return [
        ft.Row(spacing=theme.Space.M, controls=[
            ft.Icon(ft.Icons.EVENT_BUSY, color=theme.Palette.ACCENT),
            ft.Column(expand=True, tight=True, spacing=theme.Space.XS, controls=[
                ft.Text("Protect your personal time", theme_style=theme.Text.TITLE),
                ft.Text("Add periods that must remain free of classes.",
                        theme_style=theme.Text.BODY, color=theme.Palette.MUTED),
            ]),
        ]),
        BlockedForm(state),
        BlockedList(state),
    ]
