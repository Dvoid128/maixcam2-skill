# 完整应用与打包

## 目录

- [目录结构](#目录结构)
- [app.yaml](#appyaml)
- [主程序结构](#主程序结构)
- [触摸与坐标](#触摸与坐标)
- [异常与资源](#异常与资源)
- [打包验证](#打包验证)

## 目录结构

```text
my_app/
├── app.yaml
├── main.py
├── assets/       # icon、字体、图片
├── model/        # 只在应用自带模型时
└── package/      # 可选 Python 模块
```

只把运行所需文件纳入包；运行时不要依赖开发电脑绝对路径。

## app.yaml

官方 projects 常用字段：`id`、`name`、`name[zh]`、`version`、`author`、`icon`、`desc`/`desc[zh]`，以及 `include`、`files` 或 `exclude` 资源规则。仓库中存在多种历史写法，按当前 Maix App 规范和 `maixtool` 实测选择，不混用未验证字段。

最低示例见 `assets/templates/packaged-app/app.yaml`。`id` 使用稳定的小写标识；版本升级时同步修改。

## 主程序结构

1. 快速创建 Display，显示 Loading 或初始化阶段。
2. 在 `main()` 中初始化模型、摄像头、触摸和外设。
3. 用 `while not app.need_exit()` 执行应用循环。
4. 返回按钮映射到显示坐标后调用 `app.set_exit_flag(True)`。
5. 顶层捕获异常：打印 traceback，并在可用时将错误上屏；不要静默失败。
6. `finally` 先停执行器/服务，再删除或解除资源对象引用。

不要假定 `cam.close()`/`disp.close()` 在所有当前绑定存在；只有核验 API 后才调用。官方 projects 常通过对象析构或 `del cam` 切换资源。

## 触摸与坐标

摄像头、显示和触摸可能处于不同尺寸/方向。使用 `image.resize_map_pos` 或明确的比例/letterbox 偏移映射；不要直接拿摄像头像素框判断屏幕触摸。

- 返回按钮足够大，优先使用系统返回图标 `/maixapp/share/icon/ret.png`。
- UI 静态图片预加载、预缩放。
- 触摸按下/释放做边沿处理，避免一次触摸重复触发多帧。
- 使用 `image.Fit` 时同时处理黑边偏移。

## 异常与资源

初始化任何一项失败都要给出阶段和异常。异常上屏不能再依赖已经失败的摄像头；Display 也失败时至少输出控制台 traceback。

释放顺序通常是：停止 PWM/电机/服务 -> 停止通信回调 -> 删除 camera/model -> 删除 display。只调用已经验证存在的停止/关闭方法。

## 打包验证

1. 在包含 `app.yaml` 和 `main.py` 的项目根运行静态审查。
2. 检查所有 assets/model 相对路径和大小写。
3. 运行 `maixtool release` 打包；局域网开发可用 `maixtool deploy`。
4. 在设备从 Launcher 启动，验证返回键、重复进入/退出、模型缺失、断网/串口断开和长时间运行。
5. 对包含模型/大资源的包检查存储空间和首次启动时间。

