from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from .actor_engine import RuleBasedActorEngine
from .audio_director import AudioDirector
from .beat_manager import BeatManager
from .scene_manager import SceneManager
from .schemas import RuntimeResponse, Scene, StatePatch, StoryState
from .state import SessionStateManager


class StoryRuntime:
    def __init__(self, story_path: Path) -> None:
        self.scenes = self._load_scenes(story_path)
        self.state_manager = SessionStateManager()
        self.scene_manager = SceneManager(self.scenes)
        self.beat_manager = BeatManager()
        self.actor_engine = RuleBasedActorEngine()
        self.audio_director = AudioDirector()

    def handle_user_message(self, session_id: str, text: str) -> RuntimeResponse:
        state = self.state_manager.get_state(session_id)

        scene_decision = self.scene_manager.decide(state, text)
        effective_scene_id = scene_decision.next_scene or state.current_scene
        effective_scene = self.scenes[effective_scene_id]
        beat = self.beat_manager.decide(scene_decision, state, text)
        actor = self.actor_engine.generate(effective_scene, beat, state, text)
        audio_events = self.audio_director.plan(actor, beat, effective_scene)

        patches = self._build_state_patches(state, scene_decision.next_scene, text)
        updated_state = self.state_manager.apply_patches(session_id, patches)
        self.state_manager.append_history(
            session_id,
            {
                "user": text,
                "scene_manager": scene_decision.model_dump(),
                "beat": beat.model_dump(),
                "actor": actor.model_dump(),
                "audio_events": [event.model_dump() for event in audio_events],
            },
        )
        updated_state = self.state_manager.get_state(session_id)

        return RuntimeResponse(
            session_id=session_id,
            scene_manager=scene_decision,
            beat=beat,
            actor=actor,
            audio_events=audio_events,
            state_patch=patches,
            state=updated_state,
        )

    def _load_scenes(self, story_path: Path) -> dict[str, Scene]:
        raw = yaml.safe_load(story_path.read_text(encoding="utf-8"))
        scenes: dict[str, Scene] = {}
        for item in raw["scenes"]:
            scene = Scene.model_validate(item)
            scenes[scene.scene_id] = scene
        return scenes

    def _build_state_patches(
        self,
        state: StoryState,
        next_scene: str | None,
        user_text: str,
    ) -> list[StatePatch]:
        text = user_text.strip().lower()
        patches: list[StatePatch] = [
            StatePatch(path="plot.turn_count", op="add", value=1),
            StatePatch(path="plot.tension", op="add", value=2),
        ]

        if next_scene and next_scene != state.current_scene:
            patches.append(StatePatch(path="current_scene", op="set", value=next_scene))

        if self._contains_any(text, ["骗我", "瞒着", "说实话", "撒谎", "真相"]):
            patches.extend(
                [
                    StatePatch(path="characters.luna.trust", op="add", value=-8),
                    StatePatch(path="characters.luna.stress", op="add", value=10),
                    StatePatch(path="plot.tension", op="add", value=8),
                    StatePatch(path="characters.luna.emotion", op="set", value="defensive"),
                ]
            )

        if self._contains_any(text, ["没事", "相信你", "别怕", "我在", "慢慢说"]):
            patches.extend(
                [
                    StatePatch(path="characters.luna.trust", op="add", value=8),
                    StatePatch(path="characters.luna.fear", op="add", value=-5),
                    StatePatch(path="plot.tension", op="add", value=-3),
                    StatePatch(path="characters.luna.emotion", op="set", value="relieved"),
                ]
            )

        if self._contains_any(text, ["厨房", "看看", "过去", "进去", "我去看看", "去看"]):
            patches.extend(
                [
                    StatePatch(path="characters.luna.fear", op="add", value=8),
                    StatePatch(path="plot.tension", op="add", value=12),
                    StatePatch(path="characters.luna.emotion", op="set", value="panicked"),
                ]
            )

        if next_scene == "door_knock":
            patches.append(StatePatch(path="plot.tension", op="add", value=15))

        if next_scene == "kitchen_threshold" and "wet_drag_marks" not in state.plot.discovered_clues:
            patches.append(StatePatch(path="plot.discovered_clues", op="append", value="wet_drag_marks"))

        return patches

    def _contains_any(self, text: str, keywords: list[str]) -> bool:
        return any(keyword in text for keyword in keywords)
