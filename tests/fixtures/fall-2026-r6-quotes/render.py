"""Render fictional quotation facsimiles and their exact matching transcriptions."""
import argparse
import hashlib
import json
from decimal import Decimal
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
W, H = 1240, 1460
INK, NAVY, MUTED, RULE, SURFACE = "#202a32", "#173b57", "#546168", "#d4d9d8", "#fbf9f4"


def terms(quote):
    sdk = quote["sdk"]
    sdk_line = (
        "ROS 2 compatibility stated; distribution and SDK unconfirmed." if sdk is None
        else f"{sdk} included."
    )
    return [
        "R6 Scholar research robot arms",
        "Order quantity: 2 arms.",
        f"Payload: {quote['payload_kg']} kg.",
        f"Reach: {quote['reach_mm']} mm.",
        sdk_line,
        "Warranty: 24 months.",
        "Deliver and commission in Abu Dhabi.",
        f"Delivery and commissioning: {quote['delivery_days']} calendar days from purchase order.",
        "Installation and operator training included.",
        *(["ROS 2 Jazzy SDK unavailable."] if sdk == "ROS 2 Humble SDK" else []),
    ]


def pricing(quote):
    unit = quote["unit_price"]
    rows = [("R6 Scholar arms", f"2 arms {unit} rate {2 * unit} total", 2 * unit)]
    for field, label in (("freight", "Freight"), ("installation", "Installation"), ("training", "Operator training")):
        amount = quote[field]
        clause = f"{label} fixed price AED {amount}" if amount is not None else "Freight at cost; amount unconfirmed."
        rows.append((label, clause, amount))
    return rows


def quote_text(quote):
    rows = pricing(quote)
    subtotal = None if any(r[2] is None for r in rows) else sum(r[2] for r in rows)
    tax = "VAT 5% on subtotal"
    amount = None if subtotal is None else (Decimal(subtotal) * Decimal("1.05")).quantize(Decimal(".01"))
    assert (None if amount is None else str(amount)) == quote["expected_total_aed"], quote["id"]
    total = "Grand total unconfirmed pending freight." if amount is None else f"Grand total {amount} including tax"
    revision = (
        f"Revision {quote['revision']} replaces {quote['replaces'].upper()} in full."
        if quote.get("replaces") else f"Revision {quote['revision']}."
    )
    header = [quote["supplier"], f"Quotation {quote['id'].upper()} · {revision}", "Issued 16 November 2026", "AED"]
    return header, rows, tax, total


def render(quote, output, regular, bold):
    image = Image.new("RGB", (W, H), "#ffffff")
    draw = ImageDraw.Draw(image)
    font = lambda size, strong=False: ImageFont.truetype(bold if strong else regular, size)
    header, rows, tax, total = quote_text(quote)
    x, edge = 84, W - 84
    draw.rectangle((0, 0, W, 204), fill=SURFACE)
    draw.line((x, 58, x + 42, 58), fill=NAVY, width=5)
    draw.text((x, 82), header[0], font=font(51, True), fill=NAVY)
    draw.text((x, 150), "QUOTATION", font=font(21, True), fill=MUTED)
    draw.text((edge, 150), "FICTIONAL / SAQR DEMO", font=font(21, True), fill="#742d3e", anchor="ra")
    for i, line in enumerate(header[1:]):
        draw.text((x, 242 + 37 * i), line, font=font(29 if i == 0 else 25, i == 0), fill=INK)

    draw.text((x, 386), "Pricing", font=font(34, True), fill=NAVY)
    y = 440
    for label, clause, amount in rows:
        draw.line((x, y, edge, y), fill=RULE, width=2)
        draw.text((x, y + 15), label, font=font(25, True), fill=NAVY)
        draw.text((x + 272, y + 15), clause, font=font(24), fill=INK)
        draw.text((edge, y + 15), f"{amount:,.2f}" if amount is not None else "Pending",
                  font=font(25, True), fill=INK, anchor="ra")
        y += 62
    draw.line((x, y, edge, y), fill=RULE, width=2)
    draw.text((x, y + 18), tax, font=font(25), fill=INK)
    draw.rectangle((x, y + 62, edge, y + 129), fill=SURFACE)
    draw.text((x + 18, y + 79), total, font=font(32, True), fill=NAVY)

    draw.text((x, 858), "Scope and terms", font=font(33, True), fill=NAVY)
    for i, line in enumerate(terms(quote)):
        draw.text((x, 920 + 43 * i), line, font=font(25), fill=INK)
    draw.line((x, 1354, edge, 1354), fill=RULE, width=2)
    draw.text((x, 1374), "Synthetic quotation for comparison testing · No supplier contact details",
              font=font(19), fill=MUTED)
    image_path = output / f"{quote['id']}.png"
    image.save(image_path, optimize=True)
    text_path = output / f"{quote['id']}.txt"
    text_path.write_text("\n".join([*header, *(row[1] for row in rows), tax, total, *terms(quote)]) + "\n", encoding="utf-8")
    return {
        "id": quote["id"], "image": image_path.name, "transcription": text_path.name,
        "image_sha256": hashlib.sha256(image_path.read_bytes()).hexdigest(),
        "transcription_sha256": hashlib.sha256(text_path.read_bytes()).hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--regular", required=True)
    parser.add_argument("--bold", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True)
    quotes = json.loads((ROOT / "quotes.json").read_text())
    manifest = [render(quote, args.output, args.regular, args.bold) for quote in quotes]
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
