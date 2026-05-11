# 实时声音剧情导演 Demo

这是一个独立的最小可行 demo，用来验证“实时声音剧情导演系统”的基础链路。主题是“午夜公寓悬疑互动剧情”：用户在网页输入文字模拟语音输入，后端通过 WebSocket 返回 Scene Manager、Beat Manager、Actor、Audio Director 和 State Manager 的结构化结果，前端展示剧情流并用浏览器 SpeechSynthesis 播放 Luna 的台词。

当前版本不依赖真实 ASR/TTS/SFX，也不需要 API key。音效以结构化 `audio_events` 输出，并在前端用文字浮层和简单动画 mock。

## 架构说明

- `Scene Manager`：负责剧情调度，例如 `switch_scene`、`pick_speaker`、`end`。
- `Beat Manager`：决定下一拍类型，例如 `speak`、`interrupt_user`、`environment_event`、`silence`。
- `Actor Engine`：生成 Luna 的 `thought`、`action`、`environment`、`speech`、`emotion`、`voice_style`。
- `Audio Director`：把场景、节拍和角色表演转换成可执行的 `audio_events`，包括 `sfx`、`ambience`、`tts`、`silence`。
- `State Manager`：维护内存版 session 状态，包括 `current_scene`、Luna 的 `trust/fear/stress` 和剧情 `tension`。

核心响应格式是稳定 JSON，便于后续接 LLM function calling 或 structured output。

## 文件结构

```text
story_director_demo/
  README.md
  requirements.txt
  app.py
  runtime/
    __init__.py
    schemas.py
    state.py
    scene_manager.py
    beat_manager.py
    actor_engine.py
    audio_director.py
    story_runtime.py
  stories/
    midnight_apartment.yaml
  web/
    index.html
```

## 安装与启动

```bash
cd story_director_demo
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```

打开：

```text
http://127.0.0.1:8000
```

## 如何测试剧情

建议依次输入：

1. `我刚回来`
2. `厨房是不是有声音`
3. `你是不是有什么事瞒着我`
4. `我去厨房看看`
5. `我要开门`

预期能看到：

- 当前场景从 `start` 推进到 `kitchen_noise`、`kitchen_threshold`、`confrontation`、`door_knock`、`ending` 等场景。
- 每轮返回 Scene Manager 决策、Beat 类型、Luna 的 thought/action/environment/speech。
- 页面右侧状态面板展示 `current_scene`、`tension`、Luna 的 `trust/fear/stress`。
- `audio_events` 中持续出现 `ambience`，并在厨房、敲门、打断等情境出现 `metal_scrape`、`slow_drag`、`door_knock`、`sudden_sting` 等结构化音频事件。
- 有 `tts` 事件时，浏览器会朗读 Luna 的台词；有 `sfx` 事件时，右下角会显示音效 mock 提示。

## 后续接入方向

- `LLM Scene Manager`：把 `runtime/scene_manager.py` 的规则替换为 LLM structured output，仍输出 `SceneManagerDecision`。
- `LLM Actor Engine`：实现 `actor_engine.py` 中预留的 `LLMProvider`，让模型根据 scene、beat、state 和用户输入生成 `ActorOutput`。
- 真实 `ASR`：前端接 Web Audio 或服务端流式 ASR，把语音转成当前 WebSocket 的 `user_message`。
- 真实 `TTS`：由后端或前端根据 `audio_events[type=tts]` 调用 TTS，并保留 `voice_style` 控制角色声音。
- 真实 `SFX/3D Audio`：用 `audio_events` 的 `name/position/delay_ms/volume/loop` 驱动 WebAudio、FMOD、Wwise 或 3D 音频引擎。
- `Redis session`：替换 `SessionStateManager` 的内存 dict，让多进程和长会话稳定保存。
- 数据库剧情配置：把 `stories/midnight_apartment.yaml` 扩展为数据库或内容管理系统，支持多剧情、多角色和动态版本。
