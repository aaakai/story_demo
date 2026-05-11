from __future__ import annotations

from .schemas import ActorOutput, AudioEvent, BeatDecision, Scene


class AudioDirector:
    def plan(self, actor: ActorOutput, beat: BeatDecision, scene: Scene) -> list[AudioEvent]:
        events: list[AudioEvent] = [
            AudioEvent(
                type="ambience",
                name=scene.base_ambience or "room_tone",
                position="unknown",
                delay_ms=0,
                volume=0.28,
                loop=True,
            )
        ]

        if actor.speech:
            events.append(
                AudioEvent(
                    type="tts",
                    name=f"{actor.role}_speech",
                    position="front",
                    delay_ms=0 if beat.beat_type == "interrupt_user" else 250,
                    volume=1.0,
                    loop=False,
                    metadata={
                        "text": actor.speech,
                        "voice_style": actor.voice_style,
                        "priority": "high" if beat.beat_type == "interrupt_user" else "normal",
                    },
                )
            )

        if scene.scene_id == "kitchen_noise":
            events.append(self._sfx("metal_scrape", "right", 450, 0.75))
        elif scene.scene_id == "confrontation":
            events.append(self._sfx("glass_tick", "right", 700, 0.65))
        elif scene.scene_id == "kitchen_threshold":
            events.append(self._sfx("slow_drag", "right", 550, 0.8))
        elif scene.scene_id == "door_knock":
            events.append(self._sfx("door_knock", "front", 500, 0.95))
        elif scene.scene_id == "ending":
            events.append(self._sfx("lock_click", "front", 250, 0.85))

        if beat.beat_type == "interrupt_user":
            events.append(self._sfx("sudden_sting", "unknown", 0, 0.85))

        combined_text = f"{actor.action} {actor.environment}"
        if "灯" in combined_text:
            events.append(self._sfx("light_flicker", "ceiling", 200, 0.55))

        if beat.beat_type == "silence":
            events.append(
                AudioEvent(
                    type="silence",
                    name="held_breath",
                    position="unknown",
                    delay_ms=0,
                    volume=0.0,
                    loop=False,
                    metadata={"duration_ms": 1200},
                )
            )

        return events

    def _sfx(self, name: str, position: str, delay_ms: int, volume: float) -> AudioEvent:
        return AudioEvent(
            type="sfx",
            name=name,
            position=position,  # type: ignore[arg-type]
            delay_ms=delay_ms,
            volume=volume,
            loop=False,
        )
