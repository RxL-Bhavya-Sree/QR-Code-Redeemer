#!/usr/bin/env python3

import csv
import os
import sys
import uuid
from pathlib import Path


def main() -> int:
    total = 6000
    out_dir = Path("qrs")
    csv_path = Path("qrs.csv")
    progress_every = 500

    try:
        try:
            import qrcode
        except Exception as e:  # pragma: no cover
            print(
                "Error: missing dependency 'qrcode'. Install with:\n"
                "  pip install qrcode[pil]\n",
                file=sys.stderr,
            )
            raise

        # Ensure output directory exists.
        out_dir.mkdir(parents=True, exist_ok=True)

        # Collect UUIDs so we can guarantee uniqueness and write CSV once.
        uuids: list[str] = []
        seen: set[str] = set()

        for i in range(1, total + 1):
            value = str(uuid.uuid4())
            while value in seen:
                value = str(uuid.uuid4())
            seen.add(value)
            uuids.append(value)

            img = qrcode.make(value)
            img_path = out_dir / f"{i}.png"
            img.save(img_path)

            if progress_every and (i % progress_every == 0):
                print(f"Generated {i}/{total} QR codes...")

        # Write CSV (overwrite if exists).
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["qr_code", "status"])
            writer.writeheader()
            for value in uuids:
                writer.writerow({"qr_code": value, "status": "unused"})

        print(f"Success: generated {total} QR codes in '{out_dir}/' and wrote '{csv_path}'.")
        return 0

    except Exception as e:
        print(f"Failed: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

