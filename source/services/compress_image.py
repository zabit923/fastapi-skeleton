import io
import base64
from typing import BinaryIO

from PIL import Image

RESAMPLE = Image.Resampling.LANCZOS


async def compress_image_bytes_new(
    image_file: BinaryIO,
    quality: int = 75,
):
    """
    Сжимает изображение, если оно больше 1024x1024, и возвращает в байтовом формате.
    """

    image = Image.open(image_file)

    if image.width > 1024 or image.height > 1024:
        img_byte_arr = io.BytesIO()
        image.save(
            img_byte_arr,
            format="WEBP",
            optimize=True,
            quality=quality,
        )
        img_byte_arr.seek(0)
        return img_byte_arr
    else:
        image_file.seek(0)
        return image_file


async def compress_image(
    image_path: str,
    max_size=(512, 512),
    quality=80,
) -> str:
    img = Image.open(image_path)
    img.thumbnail(max_size)  # уменьшить до 512x512
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=quality)
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


async def compress_image_bytes(
    image_bytes: bytes,
    max_size=(512, 512),
    quality=80,
) -> str:
    img = Image.open(io.BytesIO(image_bytes))
    img = img.convert("RGB")

    img.thumbnail(max_size)

    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=quality)
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


async def compress_image_bytes_optimize(
    image_bytes: bytes,
    max_size: tuple[int, int] = (384, 384),
    quality: int = 65,
) -> str:
    with Image.open(io.BytesIO(image_bytes)) as img:
        img = img.convert("RGB")
        img.thumbnail(max_size, RESAMPLE)

        img.info.pop("exif", None)
        img.info.pop("icc_profile", None)

        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=quality, optimize=True)
        return base64.b64encode(buffer.getvalue()).decode("utf-8")
