from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


SceneManagerAction = Literal["init_scene", "pick_speaker", "switch_scene", "add_role", "end"]
BeatType = Literal[
    "speak",
    "interrupt_user",
    "environment_event",
    "silence",
    "switch_scene",
    "add_role",
    "end",
]
AudioEventType = Literal["sfx", "ambience", "tts", "silence"]
AudioPosition = Literal["front", "left", "right", "behind", "ceiling", "unknown"]
PatchOp = Literal["set", "add", "append"]


class UserMessage(BaseModel):
    type: Literal["user_message"] = "user_message"
    text: str = ""


class Scene(BaseModel):
    scene_id: str
    title: str
    location: str
    goal: str
    active_roles: list[str] = Field(default_factory=list)
    available_roles: list[str] = Field(default_factory=list)
    base_ambience: str = "room_tone"
    possible_audio_events: list[str] = Field(default_factory=list)
    transitions: dict[str, str] = Field(default_factory=dict)


class CharacterState(BaseModel):
    trust: int = 40
    fear: int = 70
    anger: int = 10
    stress: int = 60
    emotion: str = "nervous"


class PlotState(BaseModel):
    tension: int = 30
    discovered_clues: list[str] = Field(default_factory=list)
    turn_count: int = 0


class StoryState(BaseModel):
    current_scene: str = "start"
    characters: dict[str, CharacterState] = Field(default_factory=dict)
    plot: PlotState = Field(default_factory=PlotState)
    history: list[dict[str, Any]] = Field(default_factory=list)


class SceneManagerDecision(BaseModel):
    action: SceneManagerAction
    rationale: str
    next_scene: str | None = None
    active_roles: list[str] = Field(default_factory=list)


class BeatDecision(BaseModel):
    beat_type: BeatType
    priority: int = 50
    rationale: str
    target_scene: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class ActorOutput(BaseModel):
    role: str = "luna"
    thought: str
    action: str
    environment: str
    speech: str
    emotion: str
    voice_style: str


class AudioEvent(BaseModel):
    type: AudioEventType
    name: str
    position: AudioPosition = "unknown"
    delay_ms: int = 0
    volume: float = 1.0
    loop: bool = False
    metadata: dict[str, Any] = Field(default_factory=dict)


class StatePatch(BaseModel):
    path: str
    op: PatchOp
    value: Any


class RuntimeResponse(BaseModel):
    session_id: str
    scene_manager: SceneManagerDecision
    beat: BeatDecision
    actor: ActorOutput
    audio_events: list[AudioEvent]
    state_patch: list[StatePatch]
    state: StoryState
