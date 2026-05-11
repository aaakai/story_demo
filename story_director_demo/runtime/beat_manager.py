from __future__ import annotations

from .schemas import BeatDecision, SceneManagerDecision, StoryState


class BeatManager:
    def decide(
        self,
        scene_decision: SceneManagerDecision,
        state: StoryState,
        user_text: str,
    ) -> BeatDecision:
        text = user_text.strip().lower()

        if not text or text in {"...", "。。", "。。。"}:
            return BeatDecision(
                beat_type="silence",
                priority=35,
                rationale="用户保持沉默，下一拍让空间和环境声说话。",
                target_scene=scene_decision.next_scene,
            )

        if scene_decision.action == "end":
            return BeatDecision(
                beat_type="end",
                priority=100,
                rationale="Scene Manager 已决定进入结局。",
                target_scene=scene_decision.next_scene,
            )

        if scene_decision.action == "switch_scene":
            return BeatDecision(
                beat_type="switch_scene",
                priority=80,
                rationale="场景发生变化，下一拍要让用户感知到切场景。",
                target_scene=scene_decision.next_scene,
            )

        if self._contains_any(text, ["开门", "进去", "我去看看", "过去看看", "我进去"]):
            return BeatDecision(
                beat_type="interrupt_user",
                priority=90,
                rationale="用户试图采取高风险行动，Luna 需要打断。",
                target_scene=scene_decision.next_scene,
            )

        if state.plot.tension > 65:
            return BeatDecision(
                beat_type="environment_event",
                priority=72,
                rationale="tension 高于 65，用环境事件增加压迫感。",
                target_scene=scene_decision.next_scene,
            )

        return BeatDecision(
            beat_type="speak",
            priority=50,
            rationale="常规互动节拍，让 Luna 继续表演并回应用户。",
            target_scene=scene_decision.next_scene,
        )

    def _contains_any(self, text: str, keywords: list[str]) -> bool:
        return any(keyword in text for keyword in keywords)
