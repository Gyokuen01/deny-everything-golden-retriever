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
or JPEG at that path - after checking the asset really is a complete
JPEG, so a truncated or swapped file fails loudly instead of being
judged as a broken picture. The output is byte-identical on every run.
"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSET = os.path.join(HERE, "cartoon.jpg")
DEFAULT_OUTPUT = "/output/entry.png"
MAX_BYTES = 1_048_576  # the gate's 1 MiB cap
JPEG_SOI = b"\xff\xd8"  # start-of-image marker
JPEG_EOI = b"\xff\xd9"  # end-of-image marker


def load_cartoon(path: str = ASSET) -> bytes:
    """Read the shipped cartoon and prove it is a whole, gated JPEG."""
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
