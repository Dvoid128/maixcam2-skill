"""Minimal MaixCAM2 camera/display application."""

from maix import app, camera, display, time


WIDTH = 320
HEIGHT = 240
CAMERA_FPS = 30


def main():
    cam = None
    disp = None
    try:
        cam = camera.Camera(WIDTH, HEIGHT, fps=CAMERA_FPS)
        disp = display.Display()
        cam.skip_frames(10)
        while not app.need_exit():
            img = cam.read()
            disp.show(img)
            print(f"fps: {time.fps():.2f}")
    finally:
        if cam is not None:
            del cam
        if disp is not None:
            del disp


if __name__ == "__main__":
    main()

