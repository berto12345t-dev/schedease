"""Design tokens for the SchedEase planner."""

import flet as ft

SEED = "#2E7D32"


class Palette:
    CANVAS = ft.Colors.GREEN_50
    SURFACE = ft.Colors.WHITE
    BORDER = ft.Colors.GREEN_100
    ACCENT = ft.Colors.GREEN_800
    ACCENT_MID = ft.Colors.GREEN_500
    ACCENT_SOFT = ft.Colors.GREEN_200
    HIGHLIGHT = ft.Colors.AMBER_300
    LAVENDER = ft.Colors.PURPLE_200
    MUTED = ft.Colors.BLUE_GREY_600
    ERROR = ft.Colors.RED_800
    ERROR_SURFACE = ft.Colors.RED_50
    ERROR_BORDER = ft.Colors.RED_100


class Space:
    XS = 4
    S = 8
    M = 12
    L = 16
    XL = 24
    XXL = 32


class Radius:
    S = 8
    M = 12
    L = 16


class Text:
    DISPLAY = ft.TextThemeStyle.DISPLAY_SMALL
    TITLE = ft.TextThemeStyle.TITLE_MEDIUM
    BODY = ft.TextThemeStyle.BODY_MEDIUM
    LABEL = ft.TextThemeStyle.LABEL_MEDIUM


MAX_CONTENT_WIDTH = 820
COMPACT_BREAKPOINT = 600


def build_theme() -> ft.Theme:
    return ft.Theme(color_scheme_seed=SEED)


def build_dark_theme() -> ft.Theme:
    return ft.Theme(color_scheme_seed=SEED)
