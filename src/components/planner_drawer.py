"""State-driven navigation panel for the planner screen."""

import flet as ft

import theme

DESTINATIONS = [
    ("Overview", ft.Icons.CALENDAR_TODAY),
    ("Subjects", ft.Icons.SCHOOL),
    ("Blocked time", ft.Icons.EVENT_BUSY),
    ("Recommendations", ft.Icons.SCHEDULE),
    ("About", ft.Icons.INFO),
]


@ft.component
def PlannerDrawer(opened: bool, selected: str, on_close, on_select):
    return ft.Stack(
        expand=True,
        visible=opened,
        controls=[
            ft.Container(
                left=0,
                top=0,
                right=0,
                bottom=0,
                bgcolor=ft.Colors.with_opacity(0.42, ft.Colors.BLACK),
                on_click=on_close,
            ),
            ft.Container(
                left=0,
                top=0,
                bottom=0,
                width=280,
                bgcolor=theme.Palette.SURFACE,
                padding=theme.Space.L,
                content=ft.Column(
                    expand=True,
                    spacing=theme.Space.M,
                    controls=[
                        ft.Row(
                            spacing=theme.Space.M,
                            controls=[
                                ft.Container(
                                    width=44,
                                    height=44,
                                    alignment=ft.Alignment.CENTER,
                                    bgcolor=theme.Palette.ACCENT,
                                    border_radius=ft.BorderRadius.all(theme.Radius.M),
                                    content=ft.Icon(ft.Icons.CALENDAR_MONTH, color=ft.Colors.WHITE),
                                ),
                                ft.Column(
                                    expand=True,
                                    tight=True,
                                    spacing=theme.Space.XS,
                                    controls=[
                                        ft.Text("SchedEase", theme_style=theme.Text.TITLE),
                                        ft.Text(
                                            "CLASS SCHEDULING",
                                            theme_style=theme.Text.LABEL,
                                            color=theme.Palette.MUTED,
                                        ),
                                    ],
                                ),
                                ft.IconButton(
                                    ft.Icons.CLOSE,
                                    tooltip="Close navigation",
                                    on_click=on_close,
                                ),
                            ],
                        ),
                        ft.Divider(color=theme.Palette.BORDER),
                        ft.Text(
                            "PLAN YOUR SEMESTER",
                            theme_style=theme.Text.LABEL,
                            color=theme.Palette.MUTED,
                        ),
                        *[
                            ft.Container(
                                border_radius=ft.BorderRadius.all(theme.Radius.M),
                                bgcolor=theme.Palette.CANVAS if label == selected else ft.Colors.TRANSPARENT,
                                content=ft.ListTile(
                                    leading=ft.Icon(
                                        icon,
                                        color=theme.Palette.ACCENT if label == selected else theme.Palette.MUTED,
                                    ),
                                    title=ft.Text(
                                        label,
                                        color=theme.Palette.ACCENT if label == selected else ft.Colors.ON_SURFACE,
                                        weight=ft.FontWeight.W_600 if label == selected else ft.FontWeight.NORMAL,
                                    ),
                                    on_click=lambda e, destination=label: on_select(destination),
                                ),
                            )
                            for label, icon in DESTINATIONS
                        ],
                        ft.Container(expand=True),
                        ft.Text(
                            "Private · Session only",
                            theme_style=theme.Text.LABEL,
                            color=theme.Palette.MUTED,
                        ),
                    ],
                ),
            ),
        ],
    )
