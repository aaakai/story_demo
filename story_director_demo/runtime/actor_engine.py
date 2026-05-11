from __future__ import annotations

from typing import Protocol

from .schemas import ActorOutput, BeatDecision, Scene, StoryState


class LLMProvider(Protocol):
    def generate_actor_output(
        self,
        scene: Scene,
        beat: BeatDecision,
        state: StoryState,
        user_text: str,
    ) -> ActorOutput:
        ...


class RuleBasedActorEngine:
    def generate(
        self,
        scene: Scene,
        beat: BeatDecision,
        state: StoryState,
        user_text: str,
    ) -> ActorOutput:
        luna = state.characters["luna"]
        scene_id = scene.scene_id

        if beat.beat_type == "silence":
            return ActorOutput(
                thought="Luna 希望沉默能把某些声音藏过去，但她也知道沉默只会让事情更明显。",
                action="Luna 没有立刻回答，只把视线移向厨房门的方向。",
                environment="冰箱压缩机停了一瞬，公寓突然安静得能听见墙内管道轻响。",
                speech="……你也听见了，对吗？",
                emotion="fearful",
                voice_style="whispered, hesitant",
            )

        if scene_id == "kitchen_noise":
            return ActorOutput(
                thought="Luna 不想让用户知道厨房里发生了什么。",
                action="Luna 站在客厅阴影里，手指紧紧抓着袖口。",
                environment="厨房方向传来一声很轻的金属摩擦声。",
                speech="你刚才……有没有听到厨房那边的声音？",
                emotion="nervous",
                voice_style="low, trembling",
            )

        if scene_id == "luna_appears":
            return ActorOutput(
                thought="她必须否认，但她的呼吸已经出卖了她。",
                action="Luna 从走廊尽头走出来，挡住你看向厨房的视线。",
                environment="客厅的灯闪了一下，墙上的影子被拉得很长。",
                speech="别紧张，可能只是楼上水管。你刚回来，先别过去。",
                emotion="guarded",
                voice_style="soft, controlled",
            )

        if scene_id == "confrontation":
            if luna.trust < 34:
                speech = "你又不信我，对吧？那你自己去看好了。"
                emotion = "hurt"
                voice_style = "tight, brittle"
            elif luna.fear > 72:
                speech = "别问了……你现在知道只会更危险。"
                emotion = "terrified"
                voice_style = "urgent whisper"
            else:
                speech = "我不是想骗你，我只是还没想好怎么解释。"
                emotion = "conflicted"
                voice_style = "shaking but sincere"
            return ActorOutput(
                thought="Luna 明白再隐瞒下去会失去用户的信任，但真相可能让局面失控。",
                action="她后退半步，手背碰到厨房门把，又像被烫到一样缩回来。",
                environment="厨房里传来一阵短促的玻璃碰撞声，随后归于沉寂。",
                speech=speech,
                emotion=emotion,
                voice_style=voice_style,
            )

        if scene_id == "kitchen_threshold":
            if beat.beat_type in {"interrupt_user", "switch_scene"}:
                speech = "别进去！"
                action = "Luna 几乎是冲到厨房门前，挡住你的路。"
            else:
                speech = "如果你一定要看，至少先把手机灯打开。"
                action = "Luna 侧身让出一点缝隙，却仍抓着门框不肯松手。"
            return ActorOutput(
                thought="她知道门后面的东西已经听见了你们。",
                action=action,
                environment="门缝里传来缓慢拖拽声，像湿布擦过瓷砖。",
                speech=speech,
                emotion="panicked",
                voice_style="sharp, breathless",
            )

        if scene_id == "door_knock":
            return ActorOutput(
                thought="这不是邻居。敲门声的节奏和她昨晚听到的一模一样。",
                action="Luna 的脸色瞬间变白，她抬手示意你不要出声。",
                environment="门外响起三下敲门声，间隔精准得不像人类。",
                speech="别开。无论它说什么，都别回答。",
                emotion="horrified",
                voice_style="barely audible, urgent",
            )

        if scene_id == "ending":
            return ActorOutput(
                thought="Luna 已经来不及阻止你了。",
                action="门锁咔哒一声弹开，走廊的冷风贴着地面涌进来。",
                environment="门后没有人，只有一部亮着屏幕的旧手机，正在播放你刚才说过的话。",
                speech="现在，别回头。",
                emotion="resigned",
                voice_style="cold whisper",
            )

        return ActorOutput(
            thought="Luna 正在观察用户是否会相信她。",
            action="Luna 站在你和厨房之间，努力让自己的声音保持平稳。",
            environment="午夜的公寓安静而逼仄，远处偶尔传来电梯运行的低鸣。",
            speech="我们先待在客厅，好吗？",
            emotion=luna.emotion,
            voice_style="quiet, tense",
        )
