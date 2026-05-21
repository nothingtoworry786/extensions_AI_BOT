"""Generate placeholder PNG icons for the browser extension."""
import struct
import zlib
import os


def create_png(width, height, filename):
    """Create a simple colored PNG icon with a centered shape."""
    raw_data = bytearray()
    for y in range(height):
        raw_data.append(0)  # filter byte
        for x in range(width):
            cx, cy = width // 2, height // 2
            dx, dy = abs(x - cx), abs(y - cy)
            # Indigo base color
            r, g, b = 99, 102, 241
            if dx < width // 4 and dy < height // 4:
                # Center bolt shape - white
                raw_data.extend([255, 255, 255, 255])
            elif (x + y) % 4 < 2:
                raw_data.extend([r, g, b, 255])
            else:
                raw_data.extend([r + 20, g + 30, b - 20, 255])

    compressed = zlib.compress(bytes(raw_data))

    # PNG signature
    sig = b'\x89PNG\r\n\x1a\n'

    # IHDR chunk
    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0)
    ihdr_crc = zlib.crc32(b'IHDR' + ihdr_data) & 0xFFFFFFFF
    ihdr = struct.pack('>I', 13) + b'IHDR' + ihdr_data + struct.pack('>I', ihdr_crc)

    # IDAT chunk
    idat_crc = zlib.crc32(b'IDAT' + compressed) & 0xFFFFFFFF
    idat = struct.pack('>I', len(compressed)) + b'IDAT' + compressed + struct.pack('>I', idat_crc)

    # IEND chunk
    iend_crc = zlib.crc32(b'IEND') & 0xFFFFFFFF
    iend = struct.pack('>I', 0) + b'IEND' + struct.pack('>I', iend_crc)

    with open(filename, 'wb') as f:
        f.write(sig)
        f.write(ihdr)
        f.write(idat)
        f.write(iend)

    print(f'Created {filename} ({width}x{height})')


if __name__ == '__main__':
    assets_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets')
    os.makedirs(assets_dir, exist_ok=True)
    create_png(16, 16, os.path.join(assets_dir, 'icon16.png'))
    create_png(48, 48, os.path.join(assets_dir, 'icon48.png'))
    create_png(128, 128, os.path.join(assets_dir, 'icon128.png'))
    print('All icons created!')
