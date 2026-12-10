import struct
from PIL import Image, ImageDraw, ImageFont

class StegoError(Exception):
    pass

def add_visible_watermark(image: Image.Image, text: str) -> Image.Image:
    """Draw a simple visible owner label before embedding the hidden payload."""
    image = image.convert("RGB").copy()
    draw = ImageDraw.Draw(image, "RGBA")
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", max(14, image.width // 45))
    except OSError:
        font = ImageFont.load_default()

    margin = max(10, image.width // 50)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = max(margin, image.width - text_w - 2 * margin)
    y = max(margin, image.height - text_h - 2 * margin)
    draw.rectangle(
        (x - margin // 2, y - margin // 2, min(image.width, x + text_w + margin), min(image.height, y + text_h + margin)),
        fill=(0, 0, 0, 110)
    )
    draw.text((x, y), text, font=font, fill=(255, 255, 255, 230))
    return image

def max_payload_bytes(image: Image.Image) -> int:
    """Maximum payload bytes, accounting for a 4-byte length header."""
    pixels = image.width * image.height * 3
    return max(0, (pixels // 8) - 4)

def hide_bytes(image: Image.Image, payload: bytes) -> Image.Image:
    """Store payload length and bytes in RGB least-significant bits."""
    image = image.convert("RGB").copy()
    raw = image.tobytes()
    data = struct.pack(">I", len(payload)) + payload
    capacity = len(raw) // 8
    if len(data) > capacity:
        available = max_payload_bytes(image)
        raise StegoError(
            f"The document is too large for this image. Approximate maximum hidden payload: {available:,} bytes. "
            "Try a larger PNG image or a smaller document."
        )

    bits = []
    for byte in data:
        bits.extend((byte >> shift) & 1 for shift in range(7, -1, -1))

    pixels = bytearray(raw)
    for index, bit in enumerate(bits):
        pixels[index] = (pixels[index] & 0xFE) | bit

    return Image.frombytes("RGB", image.size, bytes(pixels))

def extract_bytes(image: Image.Image) -> bytes:
    """Read the length header and recover the embedded payload."""
    raw = image.convert("RGB").tobytes()
    if len(raw) < 32:
        raise StegoError("Image is too small to contain a payload.")

    def read_bits(start, count):
        value = 0
        for i in range(start, start + count):
            value = (value << 1) | (raw[i] & 1)
        return value

    payload_length = read_bits(0, 32)
    max_possible = (len(raw) // 8) - 4
    if payload_length <= 0 or payload_length > max_possible:
        raise StegoError("No valid hidden document was found in this image.")

    result = bytearray()
    bit_position = 32
    for _ in range(payload_length):
        value = read_bits(bit_position, 8)
        result.append(value)
        bit_position += 8
    return bytes(result)
