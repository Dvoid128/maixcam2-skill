# 摄像头、传统视觉与性能

## 目录

- [图像管线](#图像管线)
- [分辨率和格式](#分辨率和格式)
- [传统视觉顺序](#传统视觉顺序)
- [拷贝与 OpenCV](#拷贝与-opencv)
- [显示和绘制](#显示和绘制)
- [测量 FPS](#测量-fps)
- [故障定位](#故障定位)

## 图像管线

初始化只做一次：创建摄像头、显示、检测器、阈值、静态画布和通信对象。循环保持：

```text
read -> optional ROI/resize -> one core detect/infer -> state update
     -> minimum draw/report -> show -> exit check repeats
```

不要在热循环反复加载模型、字体、图片、创建检测器或重新打开设备。

## 分辨率和格式

- 传统视觉从 `320x240` 或 `320x224` 开始；只有小目标精度不足时再提高。
- 宽高使用偶数。摄像头构造是 `camera.Camera(width, height, format, ...)`。
- 灰度任务直接请求 `image.Format.FMT_GRAYSCALE`，避免 RGB 到灰度的每帧分配。
- 流媒体通常直接请求 `FMT_YVU420SP`；OpenCV 互操作才考虑 `FMT_BGR888`。
- NPU 输入严格匹配模型报告的宽、高、格式。
- `buff_num=1` 可降低采集延迟但可能丢帧；缓冲更多通常更稳却增加内存和排队延迟。闭环控制先测端到端延迟再选。
- `cam.skip_frames(n)` 可跳过启动阶段未稳定帧。

MaixCAM2 常见摄像头标称模式取决于具体传感器。标称采集帧率不是算法帧率，最终以同一分辨率、曝光、显示和算法配置实测。

## 传统视觉顺序

1. 固定相机、对焦、避免高光；颜色任务必要时固定曝光和白平衡。
2. 限定 ROI 和尺寸范围。
3. 用 `Image.find_blobs/find_lines/get_regression/find_qrcodes/...` 的底层实现产生候选。
4. 用面积、形状、位置、对比度等廉价条件筛选。
5. 对少量候选做更贵的几何或像素验证。
6. 用连续帧确认、迟滞、滤波和丢失保持稳定结果。

避免整帧 Python 逐像素遍历。若必须采样，限制在少量候选的少量点；不要在双重循环中调用 `get_pixel()`。

## 拷贝与 OpenCV

首选 `maix.image.Image` 与其 `draw_*`/`find_*`/`resize`/`crop`。`to_numpy()`、`image2cv/cv2image` 和颜色转换会引入映射、拷贝或 CPU 计算，不能默认视为零成本。

确需 OpenCV 时：

1. 先裁 ROI/降采样。
2. 每帧最多做必要的一次边界转换。
3. 使用 NumPy 向量化，不写 Python 像素循环。
4. 不在同一帧来回 `Image -> ndarray -> Image` 多次。
5. 将 OpenCV 结果的坐标映射回原图，再用 `Image.draw_*` 显示。
6. 用分段计时证明收益，若内置 Maix API 更快则回退。

## 显示和绘制

- 使用 `display.Display()`；绝不指定 `/dev/fb*`。
- 直接 `disp.show(img)`；需要适配屏幕时使用 `image.Fit`，明确坐标映射。
- 使用 `img.draw_rect/draw_line/draw_circle/draw_string/draw_image`。
- 静态 UI 元素预绘制为画布并复用；动态文字只更新必要区域。
- 多通道显示适合视频底图加 RGBA UI，但要确认通道资源和坐标系。

## 测量 FPS

在真实循环中测端到端 FPS，并可对阶段用 `time.ticks_ms()` 分段：采集、预处理、推理/检测、后处理、绘制、显示/通信。

```python
from maix import time

# 循环尾部；time.fps() 计算与上次调用之间的帧率
fps = time.fps()
```

性能报告至少写明：设备/固件、传感器、分辨率、格式、曝光/摄像头 FPS、模型、`dual_buff`、显示与通信是否开启、平均值和低分位/最慢帧。没有同配置实测时，不给伪精确数值。

## 故障定位

- `Out of fast Frame Buffer Stack Memory`: 先降分辨率/格式内存、减少 camera buffer、缩 ROI 或换更轻算法；普通 Python GC 未必有效。
- 原生层无 Python traceback 退出：逐段禁用底层操作，加入首帧和阶段日志定位崩溃点；换同功能更基础 API。
- 检测闪烁：加入连续帧确认、关联门限、迟滞或滤波，不要只堆叠单帧阈值。
- 颜色漂移：固定曝光/白平衡，现场重新采 LAB 阈值。
- 画面与结果错一帧：检查 NPU `dual_buff`。

