---
name: maixcam2-skill
description: 基于 Sipeed 官方最新 MaixPy v4/MaixCAM2 文档、examples 与 projects，设计、生成、审查和优化可运行的 MaixCAM2 Python 应用。用于摄像头与显示、传统视觉、二维码/AprilTag、YOLO/分类/分割/关键点/NPU、触摸 UI、UART/I2C/SPI/PWM/GPIO、PID 与电赛视觉控制、App 打包、API 迁移、性能诊断和代码审计；尤其用于避免 K210 旧版 sensor/LCD API、不可退出循环、帧缓冲直写、热循环内 NumPy/OpenCV 拷贝和未经核验的 API。
---

# MaixCAM2 Skill

## 工作准则

1. 先确认目标设备为 MaixCAM2、固件/MaixPy 版本、传感器或模型、输入输出、实时性指标和是否能实机验证。缺少信息时明确列出假设，不虚构 API、引脚或 FPS。
2. 把当前 Sipeed 官方源码和文档作为 API 事实来源。涉及版本敏感 API 时按 [source-provenance.md](references/source-provenance.md) 重新核验，记录参考提交或页面日期。
3. 从官方 v4 示例中选择最接近的框架，再按生产规则加固；不要原样复制示例中的 `while 1`、`while True`、硬编码设备差异或已知示例错误。永远不要借用 `examples/maixpy_v1` 的 K210 API。
4. 生成代码前按任务读取对应参考：
   - 摄像头、显示、传统视觉与性能：[vision-performance.md](references/vision-performance.md)
   - NPU、模型和双缓冲：[npu-models.md](references/npu-models.md)
   - 外设、通信、PID 和电赛结构：[peripherals-control.md](references/peripherals-control.md)
   - 完整应用、触摸 UI 与打包：[app-architecture.md](references/app-architecture.md)
   - 官方例程索引与框架映射：[official-patterns.md](references/official-patterns.md)
5. 先复制最接近的 `assets/templates/` 模板到用户工程，再做最小必要修改；不要直接修改 Skill 安装目录中的模板。
6. 生成或修改后运行 `python <skill-dir>/scripts/audit_maixpy.py <file-or-dir>`。修复所有 ERROR；逐项判断 WARNING，不能修复时在交付中解释。

## 强制代码规则

- 使用 `from maix import ...` 的 MaixPy v4 模块；禁止 `import sensor`、`import lcd`、`import LCD` 等 K210 写法。
- 长时任务使用 `while not app.need_exit():`。触摸应用调用 `app.set_exit_flag(True)` 实现返回。禁止在主循环内清除退出标志。
- 用 `display.Display()` 与 `disp.show(img)` 输出；禁止 `/dev/fb*`、framebuffer `mmap` 或向帧缓冲写数据。
- 直接处理 `maix.image.Image`，用其 `find_*`、`draw_*`、`resize`、`crop` 等 C++ 实现。只有官方 API 无法完成任务时才引入 NumPy/OpenCV，并把转换、ROI 和频率压到最低。
- 传统视觉先降低分辨率/缩小 ROI，再增加算法复杂度。颜色任务固定曝光/白平衡后再调 LAB 阈值。
- NPU 优先使用 `nn.YOLO11`、`nn.YOLO26`、`nn.Classifier` 等封装类，让预处理和后处理留在底层。摄像头尺寸与格式匹配 `model.input_width()`、`input_height()`、`input_format()`。
- 只有允许一帧延迟且内存充足时启用 `dual_buff=True`；闭环控制、精确图像-结果配对或内存紧张时用 `False`。
- 不调用未经官方当前源码/文档验证的资源释放方法。用 `try/except/finally` 报告初始化/运行错误，并在 `finally` 中删除或解除摄像头、模型、显示和外设对象引用。
- 外设先核对 MaixCAM2 引脚复用与电平。UART 收发必须共地、TX/RX 交叉；轮询循环短暂 sleep；不要混用 `read()` 与接收回调。
- 不承诺未经实测的 FPS。提供“性能瓶颈提示”，包含分辨率、格式、模型、双缓冲、主要耗时、摄像头上限、预估依据与实测方法；若无同配置证据，写“待实机测量”。

## 标准实现流程

1. 将需求拆成采集、处理/推理、状态/控制、输出/通信、退出与故障处理。
2. 在 [official-patterns.md](references/official-patterns.md) 选官方框架；确认参数顺序、返回类型、坐标系、图像格式和设备差异。
3. 先完成最小闭环：初始化一次，循环中只做采集、一次核心处理、必要绘制/发送、显示与退出检测。
4. 添加健壮性：启动信息、可调参数集中、异常可见、丢帧/空结果处理、通信校验、显式退出。
5. 做性能审查：禁止逐像素 Python 循环；复用对象；减少 resize/copy；匹配模型输入；缩小 ROI；按时序需求选择双缓冲。
6. 运行静态审查；可连接设备时再运行、读日志、测 FPS、看图像并迭代。没有设备时明确说明仅完成静态/API 级验证。

## 交付格式

交付完整代码及必要的 `app.yaml`/资源清单，并简述：

1. 核心 API 与对应官方依据。
2. 参数、接线/模型路径和现场标定步骤。
3. “性能瓶颈提示”：实测值优先；否则给有依据的范围或待测项，不把摄像头标称 FPS 当作算法 FPS。
4. 验证结果、未验证硬件项和可预见故障模式。

