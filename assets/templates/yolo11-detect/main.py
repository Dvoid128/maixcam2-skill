"""MaixCAM2 YOLO11 detection application."""

from maix import app, camera, display, image, nn, time


MODEL_PATH = "/root/models/yolo11n.mud"
CONFIDENCE = 0.50
IOU_THRESHOLD = 0.45
DUAL_BUFFER = True  # Set False when exact frame/result pairing matters.


def main():
    detector = None
    cam = None
    disp = None
    try:
        detector = nn.YOLO11(model=MODEL_PATH, dual_buff=DUAL_BUFFER)
        cam = camera.Camera(
            detector.input_width(),
            detector.input_height(),
            detector.input_format(),
        )
        disp = display.Display()
        while not app.need_exit():
            frame = cam.read()
            objects = detector.detect(frame, conf_th=CONFIDENCE, iou_th=IOU_THRESHOLD)
            for obj in objects:
                frame.draw_rect(obj.x, obj.y, obj.w, obj.h, image.COLOR_RED)
                label = f"{detector.labels[obj.class_id]}: {obj.score:.2f}"
                frame.draw_string(obj.x, max(0, obj.y - 18), label, image.COLOR_RED)
            frame.draw_string(4, 4, f"FPS:{time.fps():.1f}", image.COLOR_GREEN)
            disp.show(frame)
    finally:
        if cam is not None:
            del cam
        if detector is not None:
            del detector
        if disp is not None:
            del disp


if __name__ == "__main__":
    main()

