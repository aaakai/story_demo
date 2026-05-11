from __future__ import annotations

from copy import deepcopy
from typing import Any

from .schemas import CharacterState, PlotState, StatePatch, StoryState


class SessionStateManager:
    """Tiny in-memory state store for local demo sessions."""

    def __init__(self) -> None:
        self._sessions: dict[str, StoryState] = {}

    def create_session(self, session_id: str) -> StoryState:
        state = StoryState(
            current_scene="start",
            characters={
                "luna": CharacterState(
                    trust=40,
                    fear=70,
                    anger=10,
                    stress=60,
                    emotion="nervous",
                )
            },
            plot=PlotState(tension=30, discovered_clues=[], turn_count=0),
            history=[],
        )
        self._sessions[session_id] = state
        return deepcopy(state)

    def get_state(self, session_id: str) -> StoryState:
        if session_id not in self._sessions:
            return self.create_session(session_id)
        return deepcopy(self._sessions[session_id])

    def apply_patches(self, session_id: str, patches: list[StatePatch]) -> StoryState:
        if session_id not in self._sessions:
            self.create_session(session_id)
        state = self._sessions[session_id]
        raw_state = state.model_dump()
        for patch in patches:
            self._apply_patch(raw_state, patch)
        self._sessions[session_id] = StoryState.model_validate(raw_state)
        return deepcopy(self._sessions[session_id])

    def append_history(self, session_id: str, message: dict[str, Any]) -> StoryState:
        if session_id not in self._sessions:
            self.create_session(session_id)
        self._sessions[session_id].history.append(message)
        return deepcopy(self._sessions[session_id])

    def _apply_patch(self, root: dict[str, Any], patch: StatePatch) -> None:
        parts = patch.path.split(".")
        target: Any = root
        for part in parts[:-1]:
            if isinstance(target, dict):
                target = target.setdefault(part, {})
            else:
                raise ValueError(f"Cannot traverse patch path: {patch.path}")

        key = parts[-1]
        if patch.op == "set":
            target[key] = patch.value
        elif patch.op == "add":
            target[key] = target.get(key, 0) + patch.value
            if isinstance(target[key], int):
                target[key] = max(0, min(100, target[key]))
        elif patch.op == "append":
            target.setdefault(key, []).append(patch.value)
        else:
            raise ValueError(f"Unsupported patch op: {patch.op}")
