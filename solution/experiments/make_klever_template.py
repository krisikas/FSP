import argparse
from pathlib import Path

import cv2


def main():
    parser = argparse.ArgumentParser(description="Сделать шаблон Clover 5 из фото полки.")
    parser.add_argument("image", type=Path)
    parser.add_argument("--roi", nargs=4, type=int, metavar=("X", "Y", "WIDTH", "HEIGHT"))
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).resolve().parents[1] / "klever_template.png")
    args = parser.parse_args()

    image = cv2.imread(str(args.image), cv2.IMREAD_GRAYSCALE)
    if image is None:
        parser.error(f"Не удалось прочитать {args.image}")

    if args.roi is None:
        window = "Clover 5 ROI"
        x, y, width, height = cv2.selectROI(window, image, showCrosshair=True)
        cv2.destroyWindow(window)
    else:
        x, y, width, height = args.roi

    image_height, image_width = image.shape[:2]
    if (x < 0 or y < 0 or width <= 0 or height <= 0
            or x + width > image_width or y + height > image_height):
        parser.error("Нужна ненулевая область внутри кадра.")

    gray = image[y:y+height, x:x+width]
    template = cv2.Canny(cv2.GaussianBlur(gray, (3, 3), 0), 35, 95)
    if not cv2.countNonZero(template):
        parser.error("В выбранной области нет контуров.")
    if not cv2.imwrite(str(args.output), template):
        parser.error(f"Не удалось сохранить {args.output}")
    print(f"{args.output} ({width}x{height})")


if __name__ == "__main__":
    main()
