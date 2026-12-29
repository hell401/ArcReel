# 在 ArcReel 中使用 RainNexus

打开系统设置，新建自定义供应商。在空白表单上点击 **RainNexus**，填入[控制台模型 API Key](https://nexus.raindroprule.com/console/llm-key)，按需启用模型并保存。预设已填好地址和六个模型，无需再获取远端模型列表。已填其他地址或密钥时，请新建空白表单。

| 用途 | 模型与注意事项 |
| --- | --- |
| 文本 | GLM 5.3 Flash 走 OpenAI Chat Completions |
| 角色、道具 | Qwen Image 2.1 支持 1K、2K，MiniMax H3 Image 最高 4K。参考图用 `<Picture 1>` 等标记顺序，最多 16 张 |
| 概念图 | MOSS Image 只用文字，输出 1K PNG |
| 有声视频 | MiniMax H3 增强版支持文字、首帧或首尾帧，选择 16:9 横屏。480p 和 720p 最长 15 秒，1080p 最长 8 秒。帧使用 PNG、JPEG 或 WebP，每张不超过 32 MiB |
| 旁白 | IndexTTS-2.5 使用 OpenAI TTS 端点，预设已将生成路径改为 `/api/indextts/audio/speech`。选小禾 `xiaohe`，使用 WAV，速度 0.5 到 2，单段最多 2000 字 |

首次使用建议先选择 1K 图片预览。生成会使用账号额度，遇到余额不足请停止生成。视频任务被受理后可以沿用 ArcReel 的任务恢复机制，避免重复提交。成品地址有时效，请及时保存。详见[接口文档](https://nexus.raindroprule.com/documents)。

## 在原版 ArcReel 中单独使用图片端点

本仓库由 Fork 维护者提供。只需要图片时，可以下载 [Qwen Image 2.1](rainnexus-endpoints/rainnexus-qwen-image.json)、[MiniMax H3 Image](rainnexus-endpoints/rainnexus-minimax-image.json) 或 [MOSS Image](rainnexus-endpoints/rainnexus-moss-image.json) 的原始 JSON。先检查请求地址和字段，再到「设置 → 供应商与模型 → 自定义端点」导入。新建自定义供应商并填写 `https://nexus.raindroprule.com` 和模型密钥，绑定刚导入的端点及文件中 `suggested_models` 的模型 ID。避免与本 Fork 的内置定义重复安装。

H3 视频的帧上传依赖本 Fork 的后端代码，IndexTTS 的默认音色和输出约束也依赖本 Fork。仅复制 JSON 无法获得这些功能。

## English

This independently maintained fork adds an optional RainNexus preset. In a blank custom provider form, choose **RainNexus**, enter your [model API key](https://nexus.raindroprule.com/console/llm-key), select models and save. Generation uses paid credits. Start with one 1K image. H3 video uses landscape frames and IndexTTS-2.5 uses WAV with the `xiaohe` voice.

For an image-only setup on stock ArcReel, download one of the three image JSON files linked above, inspect it and import it under Settings → Providers and models → Custom endpoints. Set the base URL to `https://nexus.raindroprule.com`, supply your key and bind the model ID in `suggested_models` to that endpoint. H3 frame uploads and the speech defaults require this fork's backend.
