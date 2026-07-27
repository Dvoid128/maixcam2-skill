# 外设、通信与控制闭环

## 目录

- [硬件前置检查](#硬件前置检查)
- [外设初始化](#外设初始化)
- [UART 与协议](#uart-与协议)
- [视觉控制分层](#视觉控制分层)
- [实时与安全](#实时与安全)

## 硬件前置检查

生成接线表前确认具体 MaixCAM2 板型/扩展板和官方 pinmap。检查：

- IO 电压与外设电平，通常不能把 5V TTL 直接送入 3.3V IO。
- GND 共地；UART TX/RX 交叉。
- 引脚是否被摄像头、屏幕、Wi-Fi、SPI 或系统串口占用。
- 舵机/电机单独供电能力、共地、反灌和上电默认状态。
- PWM 频率、占空比与机械限位。

不要把 MaixCAM/MaixCAM Pro 的 A16/A17/A18/A19 映射直接当成 MaixCAM2。官方文档基准中 MaixCAM2 常见 UART4 板上引脚为 A21/A22、UART2 为 B0/B1，但仍需按当前硬件文档核验。

## 外设初始化

先 `pinmap.set_pin_function()`，并用 `err.check_raise()` 立即暴露失败，再构造 GPIO/UART/I2C/SPI/PWM 对象。初始化集中在循环外；异常时停止执行器并释放引用。

周期循环避免忙等。若没有硬实时要求，用 `time.sleep_ms(1)` 或基于 ticks 的节拍让出 CPU。

## UART 与协议

简单调试可用 `uart.UART`。轮询与回调二选一，不要同时使用：

```python
from maix import app, time, uart

serial = uart.UART("/dev/ttyS4", 115200)
while not app.need_exit():
    data = serial.read()
    if data:
        process(data)
    time.sleep_ms(1)
```

工程通信优先 `comm.CommProtocol`，或自定义包含以下字段的协议：帧头、版本/命令、长度、序号、负载、CRC、帧尾。明确字节序、单位、坐标原点、无效值和超时策略。

检测结果用 `struct.pack` 一次编码；限制单帧目标数和发送频率，避免串口阻塞视觉循环。接收方要处理粘包、拆包、校验失败和序号跳变。

## 视觉控制分层

按官方电赛项目提炼以下模块：

```text
Camera/Detector -> Measurement -> Association/Filter -> Error normalization
                                                       -> PID/Controller
                                                       -> PWM/UART actuator
```

- 感知层只输出测量值和有效标志。
- 状态层处理连续帧确认、滤波、丢失保持和超时。
- 控制层使用独立周期、死区、输出限幅、积分限幅/抗饱和和方向配置。
- 执行层负责 PWM/UART，并在目标丢失、异常和退出时进入安全状态。

NPU 双缓冲造成一帧延迟时要计入闭环相位延迟。优先关闭双缓冲建立稳定基线，再根据端到端测量决定是否开启。

## 实时与安全

- 用 `ticks_ms` 控制周期，不用无 sleep 的 `continue` 长时间忙等。
- 相机帧率和控制周期可以不同；控制器使用真实 `dt`。
- 目标丢失后冻结、缓慢回中或停机，策略必须明确。
- PWM 输出限制在机械安全区，上电从中位/安全值开始。
- 退出和异常路径先停执行器，再释放视觉资源。
- 打印日志限频；逐帧串口/print 可能成为主要瓶颈。

