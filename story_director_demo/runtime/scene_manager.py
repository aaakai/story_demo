from __future__ import annotations

from .schemas import Scene, SceneManagerDecision, StoryState


class SceneManager:
    def __init__(self, scenes: dict[str, Scene]) -> None:
        self.scenes = scenes

    def decide(self, state: StoryState, user_text: str) -> SceneManagerDecision:
        text = user_text.strip().lower()
        current_scene = state.current_scene
        active_roles = self.scenes[current_scene].active_roles

        if current_scene == "ending":
            return SceneManagerDecision(
                action="end",
                rationale="剧情已经进入短结局，后续输入只保持收束状态。",
                next_scene="ending",
                active_roles=active_roles,
            )

        if current_scene == "start":
            return SceneManagerDecision(
                action="switch_scene",
                rationale="用户刚回到公寓，第一轮交互触发厨房异响作为开场钩子。",
                next_scene="kitchen_noise",
                active_roles=self.scenes["kitchen_noise"].active_roles,
            )

        if current_scene == "door_knock" and self._contains_any(text, ["开门", "打开门", "门"]):
            return SceneManagerDecision(
                action="end",
                rationale="用户选择开门，进入短结局。",
                next_scene="ending",
                active_roles=self.scenes["ending"].active_roles,
            )

        if state.plot.tension > 75 and current_scene != "door_knock":
            return SceneManagerDecision(
                action="switch_scene",
                rationale="tension 已超过 75，系统用门外敲门强行升级冲突。",
                next_scene="door_knock",
                active_roles=self.scenes["door_knock"].active_roles,
            )

        if self._contains_any(text, ["骗我", "瞒着", "说实话", "撒谎", "真相"]):
            return SceneManagerDecision(
                action="switch_scene",
                rationale="用户开始质问 Luna，剧情切到 confrontation。",
                next_scene="confrontation",
                active_roles=self.scenes["confrontation"].active_roles,
            )

        if current_scene == "confrontation" and self._contains_any(
            text, ["厨房", "看看", "过去", "进去", "我去看看", "去看"]
        ):
            return SceneManagerDecision(
                action="switch_scene",
                rationale="用户在质问后仍要靠近厨房，门外敲门抢先打断行动。",
                next_scene="door_knock",
                active_roles=self.scenes["door_knock"].active_roles,
            )

        if self._contains_any(text, ["厨房", "看看", "过去", "进去", "我去看看", "去看"]):
            return SceneManagerDecision(
                action="switch_scene",
                rationale="用户表达探索厨房的意图，剧情推进到 kitchen_threshold。",
                next_scene="kitchen_threshold",
                active_roles=self.scenes["kitchen_threshold"].active_roles,
            )

        if current_scene == "kitchen_noise":
            return SceneManagerDecision(
                action="switch_scene",
                rationale="异响后 Luna 登场，给用户一个可互动的角色焦点。",
                next_scene="luna_appears",
                active_roles=self.scenes["luna_appears"].active_roles,
            )

        return SceneManagerDecision(
            action="pick_speaker",
            rationale="没有命中强转场规则，保持当前场景并选择 Luna 继续回应。",
            next_scene=current_scene,
            active_roles=active_roles,
        )

    def _contains_any(self, text: str, keywords: list[str]) -> bool:
        return any(keyword in text for keyword in keywords)
