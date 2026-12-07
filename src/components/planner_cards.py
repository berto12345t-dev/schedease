"""Shared card, field, and dropdown styling for the planner."""

import flet as ft

import theme


def planner_card(content: ft.Control, *, tint: bool = False) -> ft.Container:
    return ft.Container(
        padding=theme.Space.L,
        bgcolor=theme.Palette.CANVAS if tint else ft.Colors.WHITE,
        border=ft.Border.all(1, theme.Palette.BORDER),
        border_radius=ft.BorderRadius.all(theme.Radius.L),
        content=content,
    )


def _field_border():
    return {
        ft.ControlState.DEFAULT: ft.OutlineInputBorder(
            border_radius=theme.Radius.M,
            side=ft.BorderSide(1, theme.Palette.BORDER),
        ),
        ft.ControlState.FOCUSED: ft.OutlineInputBorder(
            border_radius=theme.Radius.M,
            side=ft.BorderSide(2, theme.Palette.ACCENT),
        ),
    }


def planner_field(label: str, **kwargs) -> ft.TextField:
    return ft.TextField(
        label=label,
        filled=True,
        fill_color=theme.Palette.CANVAS,
        border=_field_border(),
        content_padding=ft.Padding.symmetric(horizontal=theme.Space.M, vertical=theme.Space.S),
        **kwargs,
    )


def planner_dropdown(label: str, value: str, options: list[ft.DropdownOption], on_select) -> ft.Dropdown:
    return ft.Dropdown(
        label=label,
        value=value,
        options=options,
        on_select=on_select,
        filled=True,
        fill_color=theme.Palette.CANVAS,
        border=_field_border(),
        content_padding=ft.Padding.symmetric(horizontal=theme.Space.M, vertical=theme.Space.S),
        expand=True,
    )
