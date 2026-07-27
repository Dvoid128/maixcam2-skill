"""Packaged MaixCAM2 app skeleton with visible failures."""

from maix import app, camera, display, image, time


def run(disp):
    cam = camera.Camera(320, 240)
    try:
        while not app.need_exit():
            frame = cam.read()
            disp.show(frame)
    finally:
        del cam


def main():
    disp = display.Display()
    try:
        run(disp)
    except Exception:
        import traceback

        message = traceback.format_exc()
        print(message)
        error_image = image.Image(disp.width(), disp.height(), bg=image.COLOR_BLACK)
        error_image.draw_string(0, 0, message, image.COLOR_WHITE)
        disp.show(error_image)
        while not app.need_exit():
            time.sleep_ms(100)
    finally:
        del disp


if __name__ == "__main__":
    main()
