"""Generate Plasmo icon PNGs in .plasmo/gen-assets/."""
import struct
import zlib
import os


def create_png(width, height, filename):
    """Create a simple colored PNG icon."""
    raw_data = bytearray()
    for y in range(height):
        raw_data.append(0)  # filter byte
        for x in range(width):
            cx, cy = width // 2, height // 2
            dx, dy = abs(x - cx), abs(y - cy)
            r, g, b = 99, 102, 241
            if dx < width // 4 and dy < height // 4:
                raw_data.extend([255, 255, 255, 255])
            elif (x + y) % 4 < 2:
                raw_data.extend([r, g, b, 255])
            else:
                raw_data.extend([r + 20, g + 30, b - 20, 255])

    compressed = zlib.compress(bytes(raw_data))
    sig = b'\x89PNG\r\n\x1a\n'
    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0)
    ihdr_crc = zlib.crc32(b'IHDR' + ihdr_data) & 0xFFFFFFFF
    ihdr = struct.pack('>I', 13) + b'IHDR' + ihdr_data + struct.pack('>I', ihdr_crc)
    idat_crc = zlib.crc32(b'IDAT' + compressed) & 0xFFFFFFFF
    idat = struct.pack('>I', len(compressed)) + b'IDAT' + compressed + struct.pack('>I', idat_crc)
    iend_crc = zlib.crc32(b'IEND') & 0xFFFFFFFF
    iend = struct.pack('>I', 0) + b'IEND' + struct.pack('>I', iend_crc)

    with open(filename, 'wb') as f:
        f.write(sig + ihdr + idat + iend)
    print(f'Created {filename}')


if __name__ == '__main__':
    ext_dir = os.path.dirname(os.path.dirname(__file__))
    gen_dir = os.path.join(ext_dir, '.plasmo', 'gen-assets')
    os.makedirs(gen_dir, exist_ok=True)
    for size in [16, 32, 48, 64, 128]:
        create_png(size, size, os.path.join(gen_dir, f'icon{size}.plasmo.png'))
    print('All Plasmo icons generated!')
