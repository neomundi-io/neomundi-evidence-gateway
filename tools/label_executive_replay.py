#!/usr/bin/env python3
"""Label the executive PDF for the historical pack replay before publication."""

import argparse
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen.canvas import Canvas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Fresh PDF generated from the replay")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    writer = PdfWriter(clone_from=BytesIO(args.source.read_bytes()))
    first_page = writer.pages[0]
    label = "Couverture recalculée le 29 novembre 2026"
    if label in first_page.extract_text():
        parser.error("The source already carries the replay label")

    width = float(first_page.mediabox.width)
    height = float(first_page.mediabox.height)
    overlay = BytesIO()
    canvas = Canvas(overlay, pagesize=(width, height), invariant=1)
    canvas.setFillColor("#10273F")
    canvas.setFont("Helvetica-Bold", 9)
    canvas.drawString(width * 0.085, height * 0.854, label)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(
        width * 0.085, height * 0.838,
        "Le PDF est séparé du ZIP original. L’attestation porte sur le ZIP.",
    )
    canvas.save()
    overlay.seek(0)
    first_page.merge_page(PdfReader(overlay).pages[0])
    writer.write(args.output)


if __name__ == "__main__":
    main()
