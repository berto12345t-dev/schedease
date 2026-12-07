"""SchedEase Flet entry point."""

import logging

import flet as ft

import theme
from app import App

LOG_LEVEL = logging.INFO
logging.basicConfig(format="%(levelname)s %(name)s: %(message)s")
logging.getLogger("app").setLevel(LOG_LEVEL)


def main(page: ft.Page):
    page.title = "SchedEase Planner"
    page.theme = theme.build_theme()
    page.dark_theme = theme.build_dark_theme()
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = theme.Palette.CANVAS
    page.padding = 0
    page.render_views(App)


ft.run(main)
