#!/usr/bin/env python3

import argparse
import re
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Create a PDF with one QR code per page (plus page number)."
    )
    p.add_argument(
        "--input-dir",
        default="qrs",
        help='Directory containing QR PNGs (default: "qrs")',
    )
    p.add_argument(
        "--output",
        default="qrs.pdf",
        help='Output PDF filename (default: "qrs.pdf")',
    )
    p.add_argument(
        "--page-size",
        choices=["A4", "LETTER"],
        default="A4",
        help="PDF page size (default: A4)",
    )
    p.add_argument(
        "--label",
        choices=["page", "filename", "both", "none"],
        default="page",
        help='What to print under the QR (default: "page")',
    )
    p.add_argument(
        "--max-size-mm",
        type=float,
        default=140.0,
        help="Maximum QR size on page in mm (default: 140)",
    )
    return p.parse_args()


_NUMERIC_PNG = re.compile(r"^(\d+)\.png$", re.IGNORECASE)


def _sorted_pngs(input_dir: Path) -> list[Path]:
    pngs = []
    for p in input_dir.iterdir():
        if not p.is_file():
            continue
        m = _NUMERIC_PNG.match(p.name)
        if m:
            pngs.append((int(m.group(1)), p))
    pngs.sort(key=lambda t: t[0])
    return [p for _, p in pngs]


def main() -> int:
    args = parse_args()
    input_dir = Path(args.input_dir)
    output_pdf = Path(args.output)

    if not input_dir.exists() or not input_dir.is_dir():
        print(f"Error: input directory not found: '{input_dir}'.", file=sys.stderr)
        return 1

    png_paths = _sorted_pngs(input_dir)
    if not png_paths:
        print(
            f"Error: no PNGs named like '1.png', '2.png', ... found in '{input_dir}/'.",
            file=sys.stderr,
        )
        return 1

    try:
        from reportlab.lib.pagesizes import A4, LETTER
        from reportlab.lib.units import mm
        from reportlab.pdfgen import canvas
        from reportlab.lib.utils import ImageReader
    except Exception:
        print(
            "Error: missing dependency 'reportlab'. Install with:\n"
            "  python3 -m pip install reportlab\n",
            file=sys.stderr,
        )
        return 1

    page_w, page_h = (A4 if args.page_size == "A4" else LETTER)
    c = canvas.Canvas(str(output_pdf), pagesize=(page_w, page_h))

    max_size = float(args.max_size_mm) * mm
    bottom_margin = 20 * mm
    label_gap = 8 * mm
    label_font = ("Helvetica", 14)

    for idx, png in enumerate(png_paths, start=1):
        try:
            img = ImageReader(str(png))
            iw, ih = img.getSize()
            if not iw or not ih:
                raise ValueError("Invalid image dimensions")

            # Fit image within max_size square while preserving aspect ratio.
            scale = min(max_size / iw, max_size / ih, 1.0)
            dw, dh = iw * scale, ih * scale

            # Center horizontally; vertically place above label area.
            x = (page_w - dw) / 2
            y = (page_h - dh) / 2 + label_gap

            c.drawImage(img, x, y, width=dw, height=dh, preserveAspectRatio=True, mask="auto")

            # Label under QR (for identification).
            label_parts = []
            if args.label in ("page", "both"):
                label_parts.append(f"Page {idx}")
            if args.label in ("filename", "both"):
                label_parts.append(png.name)
            label_text = " • ".join(label_parts)

            if args.label != "none" and label_text:
                c.setFont(*label_font)
                c.drawCentredString(page_w / 2, bottom_margin, label_text)

            c.showPage()
        except Exception as e:
            print(f"Warning: skipped '{png}': {e}", file=sys.stderr)
            c.showPage()

    c.save()
    print(f"Success: created '{output_pdf}' with {len(png_paths)} pages.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

