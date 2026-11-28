"""生成 LocalCode 专属桌面图标 (localcode.ico)。"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_ICO = Path(__file__).resolve().parent / "localcode.ico"


def main() -> None:
    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 渐变背景圆角矩形 (#0284C7 -> #10B981)
    pad = 14
    grad = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    g_pix = grad.load()
    for y in range(size):
        for x in range(size):
            t = (x + y) / (2.0 * size)
            r = int(2 + (16 - 2) * t)
            g = int(132 + (185 - 132) * t)
            b = int(199 + (129 - 199) * t)
            g_pix[x, y] = (r, g, b, 255)

    mask = Image.new("L", (size, size), 0)
    m_draw = ImageDraw.Draw(mask)
    m_draw.rounded_rectangle([pad, pad, size - pad, size - pad], radius=54, fill=255)
    img.paste(grad, (0, 0), mask)

    # 内层微高光描边
    draw.rounded_rectangle(
        [pad + 2, pad + 2, size - pad - 2, size - pad - 2],
        radius=52,
        outline=(255, 255, 255, 70),
        width=4,
    )

    # 绘制居中 </> 代码符号
    font = None
    for font_path in [
        r"C:\Windows\Fonts\consolab.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
    ]:
        if Path(font_path).exists():
            font = ImageFont.truetype(font_path, 108)
            break
    if font is None:
        font = ImageFont.load_default()

    text = "</>"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (size - tw) / 2 - bbox[0]
    ty = (size - th) / 2 - bbox[1] - 4
    draw.text((tx, ty), text, font=font, fill=(255, 255, 255, 255))

    img.save(OUT_ICO, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    print(f"[OK] Icon generated: {OUT_ICO}")


if __name__ == "__main__":
    main()
