# 官方例程框架索引

## 目录

- [选择顺序](#选择顺序)
- [最小采集显示](#最小采集显示)
- [传统视觉](#传统视觉)
- [NPU 与跟踪](#npu-与跟踪)
- [流媒体](#流媒体)
- [外设与通信](#外设与通信)
- [完整 App](#完整-app)
- [电赛闭环](#电赛闭环)

所有路径均相对 `sipeed/MaixPy` 仓库。初始研究提交见 [source-provenance.md](source-provenance.md)。

## 选择顺序

1. 先从 `projects/` 选择最接近的完整应用结构。
2. 再从 `examples/` 抽取单一 API 的最小调用。
3. 用官方 Wiki/API 文档核验签名、格式、设备限制。
4. 按本 Skill 强制规则补退出、异常、性能和资源管理。

## 最小采集显示

- `examples/vision/camera/camera_capture.py`: `Camera -> read -> Display.show`，并用 `time.fps()` 测循环帧率。
- `examples/vision/display/display_show.py`: 创建 Image、硬件侧绘图与显示。
- `examples/vision/display/display_multi_channel.py`: 多显示通道和 RGBA UI 叠加。
- `examples/vision/camera/camera_capture.py` 的构造顺序是宽、高；不要把竖屏需求误写成参数倒置。

推荐框架：

```python
from maix import app, camera, display

cam = camera.Camera(320, 240)
disp = display.Display()
while not app.need_exit():
    img = cam.read()
    disp.show(img)
```

## 传统视觉

- `examples/vision/image_basic/find_blobs.py`: LAB 阈值、连通域、`Blob.corners()`。
- `find_lines.py` / `line_tracking.py`: 直线与颜色回归。
- `find_rects.py` / `find_circles.py`: 几何候选；高分辨率时注意本地高速帧缓冲。
- `find_qrcodes_faster.py`: 复用 `image.QRCodeDetector()`，避免每帧重复构造检测器。
- `find_apriltags.py` / `find_barcodes.py`: 标签与条码结果、角点和 ROI。
- `projects/app_scan_qrcode/main.py`: 缩小图像检测、坐标映射回原图、触摸 UI 和协议上报。

框架要点：对象在循环外创建；先 ROI/降采样，底层检测后把坐标映射回显示图；直接用 `img.draw_*`。

## NPU 与跟踪

- `examples/vision/ai_vision/nn_yolo11_detect.py`: 当前 YOLO11 检测最小框架。
- `nn_yolo26_detect.py`: YOLO26 检测。
- `nn_yolo11_seg.py`, `nn_yolo11_obb.py`, `nn_yolo11_pose.py`: 分割、旋转框和关键点。
- `nn_classifier.py`: 分类器与模型输入尺寸/格式匹配。
- `nn_self_learn_classifier*.py`, `nn_self_learn_tracker.py`: 自学习分类与目标追踪。
- `examples/vision/tracker/tracker_bytetrack.py`: 检测结果与 ByteTrack 结合。
- `projects/app_tracker_counter/main.py`: 检测、跟踪和过线计数的应用级组织。
- `projects/app_yolov8_seg/main.py`: 触摸返回、异常上屏与分割掩膜绘制。

必须从模型对象取得输入宽高和格式。`dual_buff=True` 是吞吐/延迟/内存取舍，不是无条件优化。

## 流媒体

- `examples/vision/streaming/rtsp.py`: `FMT_YVU420SP` 摄像头直接绑定 RTSP，避免 RGB 转换。
- `rtmp_stream.py`, `webrtc.py`, `uvc_stream.py`: 对应协议的原生图像格式和服务绑定。
- `projects/app_rtsp/main.py`, `app_webrtc_stream/main.py`: 应用级控制与配置。

流媒体优先使用编码器/协议要求的原生格式。补充 `app.need_exit()` 和服务关闭；不要只用永久 sleep 保活。

## 外设与通信

- `examples/peripheral/pinmap/*`: 先做引脚复用。
- `gpio`, `i2c`, `spi`, `pwm`, `uart`: 对应设备最小调用。
- `examples/peripheral/uart/comm_uart*.py`: 轮询、二进制和回调三种串口方式。
- `examples/protocol/comm_protocol_yolov5.py`: `CommProtocol` 上报检测结果和结构化二进制编码。
- `examples/protocol/comm_modbus_*.py`: RTU/TCP Modbus。

## 完整 App

- `projects/*/app.yaml`: 应用元数据、资源 include/files/exclude。
- `projects/app_yolov8_seg`: `main(disp)`、返回按钮、异常上屏。
- `projects/app_scan_qrcode`: 字体/图片资源、触摸区域、通信报告。
- `projects/app_face_*`, `app_hand_*`, `app_ocr`: 模型应用的组织方式。
- 官方流程：项目根含 `main.py` 和 `app.yaml`，用 `maixtool release` 打包、`maixtool deploy` 部署。

## 电赛闭环

- `projects/demo_diansai_2025_E_circle_track`: 检测、坐标误差、PID、PWM 舵机和调试显示分层。
- `projects/demo_block_tracking`: 视觉目标、舵机控制和数据包模块化。

提炼结构而非照抄算法：`Perception -> measurement -> filter/state -> normalized error -> PID/controller -> actuator`。视觉帧与控制周期分开计时，设置死区、饱和、丢目标策略和安全初值。

