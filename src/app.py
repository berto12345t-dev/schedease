"""SchedEase app state provider and routes."""

import flet as ft

from state import AppState, StateContext
from views.planner import PlannerScreen

ROUTES = [ft.Route(component=PlannerScreen)]


@ft.component
def App():
    state, _set_state = ft.use_state(AppState)
    return StateContext(state, lambda: ft.Router(ROUTES, manage_views=True))
