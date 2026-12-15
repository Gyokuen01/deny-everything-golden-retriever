"""Deny Everything: the golden retriever sofa cushion cartoon.

The whole joke has to land in one square frame, with no caption:

* a golden retriever sits bolt upright in the exact centre of the sofa,
  planted like royalty on a throne;
* the cushion under him has exploded - the teal cover is ripped open in
  a jagged starburst seam and its torn flaps curl outward;
* white stuffing drifts everywhere: mounded around the dog, spilling
  off the sofa onto the floor, floating in the air, and stuck in tufts
  on his head, ear and nose;
* the two side cushions are still neat and intact, so the damage reads
  as one cushion, one culprit, no ambiguity;
* and the face sells the denial - half-lidded eyes glancing sideways,
  chin raised, a smug closed-mouth smile, one paw resting regally on
  a mound of fluff, tail thumping. Nothing happened. Obviously.
  A crooked picture frame on the wall quietly disagrees.

The cartoon ships beside this program as ``cartoon.jpg`` (1024x1024
JPEG, well under the 1 MiB gate). Running the program writes those
exact bytes to ``/output/entry.png`` - the gate accepts a whole PNG
or JPEG at that path - after proving the asset is a complete JPEG of
exactly 1024x1024, so a truncated, swapped or wrongly sized file
fails loudly instead of being judged as a broken picture. The output
is byte-identical on every run.
"""

from __future__ import annotations

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSET = os.path.join(HERE, "cartoon.jpg")
DEFAULT_OUTPUT = "/output/entry.png"
MAX_BYTES = 1_048_576  # the gate's 1 MiB cap
EXPECTED_SIZE = (1024, 1024)
JPEG_SOI = b"\xff\xd8"  # start-of-image marker
JPEG_EOI = b"\xff\xd9"  # end-of-image marker
# Start-of-frame markers that carry the picture dimensions. C4 (DHT),
# C8 (JPG) and CC (DAC) sit in the same range but are not frames.
SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
               0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Walk the JPEG segments and return (width, height) from the frame."""
    pos = 2  # skip the start-of-image marker
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"corrupt JPEG: expected a marker at byte {pos}")
        marker = data[pos + 1]
        if marker in SOF_MARKERS:
            # Segment: length(2) precision(1) height(2) width(2).
            height, width = struct.unpack_from(">HH", data, pos + 5)
            return width, height
        if marker == 0xDA:  # start of scan: no frame header before image data
            break
        (segment_length,) = struct.unpack_from(">H", data, pos + 2)
        if segment_length < 2:
            raise ValueError("corrupt JPEG: segment length under 2")
        pos += 2 + segment_length
    raise ValueError("no JPEG frame header found before the image data")


def load_cartoon(path: str = ASSET) -> bytes:
    """Read the shipped cartoon and prove it passes the picture gate."""
    with open(path, "rb") as handle:
        data = handle.read()
    if len(data) == 0:
        raise ValueError("cartoon.jpg is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(f"cartoon.jpg is {len(data)} bytes, over the 1 MiB gate")
    if not data.startswith(JPEG_SOI):
        raise ValueError("cartoon.jpg does not start with a JPEG signature")
    if not data.rstrip().endswith(JPEG_EOI):
        raise ValueError("cartoon.jpg is truncated: no JPEG end marker")
    size = jpeg_dimensions(data)
    if size != EXPECTED_SIZE:
        raise ValueError(f"cartoon.jpg is {size[0]}x{size[1]}, gate wants 1024x1024")
    return data


def write_entry(output: str = DEFAULT_OUTPUT) -> int:
    """Write the cartoon to the entry path; return the byte count."""
    data = load_cartoon()
    directory = os.path.dirname(os.path.abspath(output))
    os.makedirs(directory, exist_ok=True)
    # Write beside the target, then rename, so the judge never sees a
    # half-written picture if the run is interrupted mid-write.
    staging = output + ".tmp"
    with open(staging, "wb") as handle:
        handle.write(data)
    os.replace(staging, output)
    return len(data)


def main(argv: list[str]) -> int:
    output = argv[1] if len(argv) > 1 else DEFAULT_OUTPUT
    written = write_entry(output)
    print(f"wrote {written} bytes to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
