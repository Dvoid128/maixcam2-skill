# NPU、模型与双缓冲

## 目录

- [优先封装类](#优先封装类)
- [标准框架](#标准框架)
- [双缓冲](#双缓冲)
- [模型与设备](#模型与设备)
- [自定义前后处理](#自定义前后处理)
- [性能检查](#性能检查)

## 优先封装类

优先使用官方任务封装：`nn.YOLO11`、`nn.YOLO26`、`nn.YOLOv8`、`nn.Classifier`、`nn.FaceRecognizer`、`nn.HandLandmarks`、`nn.PP_OCR`、跟踪器等。封装类把模型元数据、预处理和后处理留在 C++/NPU 路径，通常比 Python 自行解码输出可靠。

不要凭记忆替换类名或检测参数。每次从同提交官方示例/API 文档确认构造器、`detect/classify` 参数和结果字段。

## 标准框架

```python
from maix import app, camera, display, image, nn

detector = nn.YOLO11(model="/root/models/yolo11n.mud", dual_buff=True)
cam = camera.Camera(detector.input_width(), detector.input_height(), detector.input_format())
disp = display.Display()

while not app.need_exit():
    img = cam.read()
    objects = detector.detect(img, conf_th=0.5, iou_th=0.45)
    for obj in objects:
        img.draw_rect(obj.x, obj.y, obj.w, obj.h, image.COLOR_RED)
    disp.show(img)
```

用模型输入尺寸和格式配置摄像头，避免额外 resize/color conversion。分割使用官方 `draw_seg_mask` 等方法，不在 Python 遍历 mask。

## 双缓冲

`dual_buff=True` 让 CPU 预/后处理与 NPU 推理流水并行，吞吐通常明显提升，但有两个代价：

- 返回结果属于上一次输入，存在一帧错位/延迟。
- 使用两份缓冲，增加内存。

选择规则：

- 展示、计数、吞吐优先且能接受一帧延迟：可启用。
- 云台/小车闭环、抓拍绑定、坐标精确同步：默认禁用，除非显式处理时间戳和帧对应。
- 内存不足：禁用或降低输入尺寸。

## 模型与设备

- 使用 `.mud` 模型及其元数据；不要仅换文件名而假定输入/标签/后处理兼容。
- MaixCAM2 的模型转换节点和量化建议可能不同于 MaixCAM；按当前官方 MaixCAM2 转换文档选择。
- 系统 AI-ISP 可占用部分 NPU 资源。性能评估要记录 `maix_npu_ai_isp` 状态。
- 模型路径、标签、任务类型和输出节点必须共同匹配。
- 模型文件缺失时在初始化阶段给清晰错误，不进入空循环。

## 自定义前后处理

只有官方封装不支持任务时才使用 `nn.NN` 和 `tensor`：

1. 读取 `inputs_info()`/`outputs_info()`，不要硬猜 shape/name/dtype。
2. 使用官方 tensor 转换函数，并明确 `copy=False` 的生命周期；保留借用数据的所有者引用。
3. 避免 Python 多层循环解码大张量；优先 NumPy 向量化或下沉到 MaixCDK/C++。
4. 对异步/双缓冲 forward 明确等待和输出生命周期。
5. 在小批真实数据上验证预处理、坐标反变换、NMS 和标签映射。

## 性能检查

- 推理模型与输入尺寸是否为完成任务的最小配置。
- 摄像头是否直接输出模型格式。
- 后处理是否使用官方封装。
- `dual_buff` 是否符合延迟和内存目标。
- 绘制/通信是否成为瓶颈。
- 温度、AI-ISP、曝光和摄像头 FPS 是否改变吞吐。
- 报告端到端 FPS/延迟，不只报告裸 NPU 时间。

