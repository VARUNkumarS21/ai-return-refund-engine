import os
from PIL import Image, ImageDraw, ImageFont

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "report_assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

# Try loading system font
def get_font(size, bold=False):
    font_paths = [
        "C:\\Windows\\Fonts\\segoeui.ttf" if not bold else "C:\\Windows\\Fonts\\segoeuib.ttf",
        "C:\\Windows\\Fonts\\arial.ttf" if not bold else "C:\\Windows\\Fonts\\arialbd.ttf",
        "C:\\Windows\\Fonts\\calibri.ttf" if not bold else "C:\\Windows\\Fonts\\calibrib.ttf",
    ]
    for p in font_paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()

# -------------------------------------------------------------
# GRAPHIC 1: Slide 1 Hero Graphic (1200 x 800)
# -------------------------------------------------------------
def make_hero_graphic():
    w, h = 1200, 800
    img = Image.new("RGBA", (w, h), (248, 250, 252, 255))
    draw = ImageDraw.Draw(img)

    # Outer container with rounded corners
    draw.rounded_rectangle([20, 20, w - 20, h - 20], radius=24, fill=(255, 255, 255, 255), outline=(200, 216, 228, 255), width=3)

    # Header accent pill
    draw.rounded_rectangle([380, 50, 820, 105], radius=28, fill=(43, 103, 119, 255))
    f_pill = get_font(26, bold=True)
    draw.text((600, 77), "REVERA COGNITIVE CORE", fill=(255, 255, 255, 255), font=f_pill, anchor="mm")

    # Central Shield Graphic
    cx, cy = 600, 390
    draw.ellipse([cx - 150, cy - 150, cx + 150, cy + 150], fill=(200, 216, 228, 90), outline=(82, 171, 152, 255), width=4)
    draw.ellipse([cx - 110, cy - 110, cx + 110, cy + 110], fill=(43, 103, 119, 255), outline=(24, 55, 64, 255), width=3)

    f_shield_h1 = get_font(34, bold=True)
    f_shield_h2 = get_font(18, bold=True)
    draw.text((cx, cy - 25), "EVIDENCE", fill=(255, 255, 255, 255), font=f_shield_h1, anchor="mm")
    draw.text((cx, cy + 15), "DECISION ENGINE", fill=(200, 216, 228, 255), font=f_shield_h2, anchor="mm")
    draw.text((cx, cy + 45), "[ P(fraud) & Cost(Action) ]", fill=(82, 171, 152, 255), font=get_font(15, bold=True), anchor="mm")

    # 4 Orbiting Satellite Badges
    badges = [
        (220, 230, "Claim Parser", "Multilingual NLP & Regex", (82, 171, 152)),
        (980, 230, "Image Forensics", "EXIF & 64-bit DCT pHash", (43, 103, 119)),
        (220, 550, "Logistics Telemetry", "Weight Delta & Carrier POD", (43, 103, 119)),
        (980, 550, "Identity Graph", "Syndicate Ring Clustering", (82, 171, 152)),
    ]

    for bx, by, title, subtitle, col in badges:
        # Connecting line to center
        draw.line([bx, by, cx, cy], fill=(200, 216, 228, 200), width=3)
        # Card
        bw, bh = 280, 110
        draw.rounded_rectangle([bx - bw//2, by - bh//2, bx + bw//2, by + bh//2], radius=16, fill=(242, 242, 242, 255), outline=col, width=3)
        draw.text((bx, by - 18), title, fill=(24, 55, 64, 255), font=get_font(21, bold=True), anchor="mm")
        draw.text((bx, by + 16), subtitle, fill=(43, 103, 119, 255), font=get_font(15, bold=False), anchor="mm")

    # Bottom summary tag
    draw.rounded_rectangle([320, 690, 880, 750], radius=16, fill=(24, 55, 64, 255))
    draw.text((600, 720), "Automated Resolutions: Instant Refund | Doorstep Exchange | Triage Queue", fill=(255, 255, 255, 255), font=get_font(18, bold=True), anchor="mm")

    out_path = os.path.join(ASSETS_DIR, "slide1_hero_graphic.png")
    img.save(out_path, "PNG")
    print(f"Hero graphic saved: {out_path}")

# -------------------------------------------------------------
# GRAPHIC 2: Slide 4 Multi-Sensor Engine (1200 x 800)
# -------------------------------------------------------------
def make_sensor_diagram():
    w, h = 1200, 800
    img = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)

    # 4 distinct sensor cards on left & right converging into central Evidence Graph
    draw.rounded_rectangle([20, 20, w - 20, h - 20], radius=20, fill=(248, 250, 252, 255), outline=(200, 216, 228, 255), width=2)

    cx, cy = 600, 400
    # Central Evidence Graph Node
    draw.rounded_rectangle([cx - 160, cy - 140, cx + 160, cy + 140], radius=20, fill=(43, 103, 119, 255), outline=(24, 55, 64, 255), width=3)
    draw.text((cx, cy - 70), "EVIDENCE", fill=(255, 255, 255, 255), font=get_font(26, bold=True), anchor="mm")
    draw.text((cx, cy - 35), "GRAPH", fill=(82, 171, 152, 255), font=get_font(26, bold=True), anchor="mm")
    draw.line([cx - 110, cy - 5, cx + 110, cy - 5], fill=(200, 216, 228, 255), width=2)
    draw.text((cx, cy + 25), "+ Supporting Facts", fill=(200, 255, 200, 255), font=get_font(16, bold=True), anchor="mm")
    draw.text((cx, cy + 55), "- Contradicting Facts", fill=(255, 180, 180, 255), font=get_font(16, bold=True), anchor="mm")
    draw.text((cx, cy + 85), "? Missing Telemetry", fill=(255, 230, 180, 255), font=get_font(16, bold=True), anchor="mm")

    # Sensor nodes
    sensors = [
        (220, 190, "Sensor 1: Claim Parser", ["Regex Intent Tokenizer", "Hinglish Slang Support", "Jaccard Syndicate Match"], (82, 171, 152)),
        (980, 190, "Sensor 2: Image Forensics", ["Piexif Camera Metadata", "Photoshop/GIMP Detection", "64-bit DCT pHash Index"], (43, 103, 119)),
        (220, 610, "Sensor 3: Logistics Check", ["Delivery POD Comparison", "Dispatch vs Return Weight", "Courier Mishandling Rate"], (43, 103, 119)),
        (980, 610, "Sensor 4: Identity Graph", ["Category Return Velocity", "Device & Address Clusters", "Coordinated Abuse Rings"], (82, 171, 152)),
    ]

    for sx, sy, stitle, lines, scol in sensors:
        # Arrow line to center
        draw.line([sx, sy, cx, cy], fill=scol, width=4)
        # Card
        draw.rounded_rectangle([sx - 190, sy - 90, sx + 190, sy + 90], radius=16, fill=(255, 255, 255, 255), outline=scol, width=3)
        draw.rounded_rectangle([sx - 190, sy - 90, sx + 190, sy - 45], radius=16, fill=scol)
        draw.text((sx, sy - 67), stitle, fill=(255, 255, 255, 255), font=get_font(17, bold=True), anchor="mm")
        
        for idx, line in enumerate(lines):
            draw.text((sx, sy - 15 + idx * 30), f"• {line}", fill=(24, 55, 64, 255), font=get_font(15, bold=False), anchor="mm")

    out_path = os.path.join(ASSETS_DIR, "slide4_sensor_diagram.png")
    img.save(out_path, "PNG")
    print(f"Sensor diagram saved: {out_path}")

# -------------------------------------------------------------
# GRAPHIC 3: Slide 8 Multi-Category Scenarios (1200 x 800)
# -------------------------------------------------------------
def make_product_scenarios():
    w, h = 1200, 800
    img = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle([20, 20, w - 20, h - 20], radius=20, fill=(248, 250, 252, 255), outline=(200, 216, 228, 255), width=2)

    # 3 Columns for Electronics, Clothing, FMCG
    cols = [
        (215, "ELECTRONICS", "Samsung 55\" 4K TV / Galaxy S23", [
            ("Order Value", "₹44,990 - ₹54,999 (High GMV)"),
            ("Defect Types", "Spiderweb Panel Crack / Screen"),
            ("Evidence Check", "EXIF Camera Tags, Serial, Weight"),
            ("Resolution", "Route to Technician Review"),
            ("Syndicate Risk", "Reused Images / Photoshop Edit")
        ], (43, 103, 119)),
        (600, "CLOTHING / FOOTWEAR", "Nike Pegasus 40 / Formal Shirt", [
            ("Order Value", "₹2,299 - ₹4,495 (Medium GMV)"),
            ("Defect Types", "Sole Separation / Sizing Mismatch"),
            ("Evidence Check", "Fabric Inspection, Size Tag"),
            ("Resolution", "Offer Free Doorstep Exchange"),
            ("Financial Goal", "Preserve GMV, Zero Margin Loss")
        ], (82, 171, 152)),
        (985, "FMCG / GROCERY", "Dabur Honey 1kg / Olive Oil", [
            ("Order Value", "₹399 - ₹899 (Low GMV)"),
            ("Defect Types", "Shattered Glass Jar / Leaking"),
            ("Evidence Check", "POD Comparison, Authentic EXIF"),
            ("Resolution", "Instant Auto-Refund & Write-Off"),
            ("Economic Rationale", "Eliminates ₹115 Reverse Freight")
        ], (24, 55, 64))
    ]

    for cx, title, subtitle, bullets, col in cols:
        cw, ch = 350, 720
        # Card outer
        draw.rounded_rectangle([cx - cw//2, 40, cx + cw//2, 760], radius=18, fill=(255, 255, 255, 255), outline=col, width=3)
        # Header block
        draw.rounded_rectangle([cx - cw//2, 40, cx + cw//2, 130], radius=18, fill=col)
        draw.text((cx, 75), title, fill=(255, 255, 255, 255), font=get_font(21, bold=True), anchor="mm")
        draw.text((cx, 110), subtitle, fill=(200, 216, 228, 255), font=get_font(13, bold=True), anchor="mm")

        # Content bullets
        top_y = 160
        for b_title, b_val in bullets:
            draw.rounded_rectangle([cx - cw//2 + 15, top_y, cx + cw//2 - 15, top_y + 95], radius=10, fill=(242, 242, 242, 255))
            draw.text((cx - cw//2 + 25, top_y + 22), b_title, fill=col, font=get_font(15, bold=True))
            draw.text((cx - cw//2 + 25, top_y + 55), b_val, fill=(24, 55, 64, 255), font=get_font(13, bold=False))
            top_y += 115

    out_path = os.path.join(ASSETS_DIR, "slide8_product_scenarios.png")
    img.save(out_path, "PNG")
    print(f"Product scenarios diagram saved: {out_path}")

if __name__ == "__main__":
    make_hero_graphic()
    make_sensor_diagram()
    make_product_scenarios()
