# 官方来源与核验规则

## 基准快照

本 Skill 初始研究基于 Sipeed `MaixPy` 仓库 `main` 分支提交：

- commit: `9ce918e6f3e17b882535186c48d28803481ca40e`
- 提交时间: `2026-07-23T14:18:59+08:00`
- `examples`: 211 个文件，其中 206 个 Python 文件
- `projects`: 384 个文件，其中 95 个 Python 文件

入口：

- <https://github.com/sipeed/MaixPy/tree/main/examples>
- <https://github.com/sipeed/MaixPy/tree/main/projects>
- <https://wiki.sipeed.com/maixpy/doc/zh/>
- <https://github.com/sipeed/MaixPy>

## 事实优先级

1. 目标设备上当前安装版本的可查询 API/运行结果。
2. 同版本 MaixPy 自动生成 API 文档和源码绑定。
3. Sipeed `main` 分支最新 v4 示例与 projects。
4. 官方 Wiki 教程。
5. 第三方文章只能提供思路，不能单独证明 API 签名。

## 版本敏感任务的核验步骤

1. 获取当前 `sipeed/MaixPy` 的 HEAD 提交并记录哈希。
2. 在 `examples/`、`projects/` 和官方 API 文档同时搜索目标类或方法。
3. 至少找到一个与设备类别、输入格式和任务相同的 v4 使用点。
4. 若示例与文档冲突，以目标固件的实际 API 和同提交绑定定义为准，并向用户说明差异。
5. 不从 `examples/maixpy_v1` 迁移 API；该目录只用于识别旧代码。

## 已观察到的官方示例差异

官方示例兼顾演示、历史兼容和简洁性，不代表可逐字投入现场：

- 一些基础视觉示例仍使用 `while 1`；生成工程时改为 `while not app.need_exit()`。
- 流媒体示例可能用 `while True` 维持服务；成品应用仍要加入退出检测与服务停止逻辑。
- `projects` 展示了更完整的触摸返回、异常上屏、`app.yaml` 和资源组织，优先用于应用级框架。
- 个别示例可能存在拼写或变量问题；同时核对文档和其它使用点，不因“官方示例”身份跳过审查。
- MaixCAM、MaixCAM Pro 与 MaixCAM2 的屏幕、传感器、NPU和引脚不同；不可直接套用硬件常量。

## 引用方式

在生成的设计说明中给出具体源码路径和固定提交链接，例如：

`https://github.com/sipeed/MaixPy/blob/9ce918e6f3e17b882535186c48d28803481ca40e/examples/vision/ai_vision/nn_yolo11_detect.py`

如已重新核验更新提交，使用新哈希替换基准哈希。

