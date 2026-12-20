"""
Enhanced Amazon & Flipkart Style E-Commerce Asset Generator.
Creates realistic catalog images, delivery proof photos, and realistic damaged/defective
photos across Electronics, Clothing/Fashion, and FMCG/Grocery categories.
"""

import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import piexif

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
CATALOG_DIR = os.path.join(STATIC_DIR, "catalog")
DELIVERY_DIR = os.path.join(STATIC_DIR, "delivery")
DEFECTS_DIR = os.path.join(STATIC_DIR, "defects")

os.makedirs(CATALOG_DIR, exist_ok=True)
os.makedirs(DELIVERY_DIR, exist_ok=True)
os.makedirs(DEFECTS_DIR, exist_ok=True)

# Product definitions covering Electronics, Clothing, and FMCG
PRODUCTS = [
    # --- ELECTRONICS ---
    {
        "id": "PRD-TV-55",
        "sku": "ELEC-TV-55-4K",
        "title": "Samsung 55\" Crystal 4K UHD Smart TV",
        "category": "Electronics",
        "price": 44990.0,
        "variant": "55 Inch / AirSlim / HDR10+",
        "weight_grams": 14200,
        "category_avg_return_rate": 0.04,
        "bg_color": (15, 23, 42),
        "primary_color": (56, 189, 248),
        "icon_type": "tv",
        "defect_type": "tv_cracked_screen",
        "defect_title": "Cracked Display Panel on Delivery",
        "defect_desc": "Spiderweb impact crack across LED panel. TV shows black/glitched vertical lines when powered on."
    },
    {
        "id": "PRD-PHN-S23",
        "sku": "ELEC-PHN-S23-5G",
        "title": "Samsung Galaxy S23 5G (Phantom Black, 128GB)",
        "category": "Electronics",
        "price": 54999.0,
        "variant": "128GB / 8GB RAM / Phantom Black",
        "weight_grams": 450,
        "category_avg_return_rate": 0.03,
        "bg_color": (24, 24, 27),
        "primary_color": (168, 85, 247),
        "icon_type": "phone",
        "defect_type": "phone_shattered_lens",
        "defect_title": "Rear Triple Camera Lens Shattered",
        "defect_desc": "Glass lens over 50MP primary sensor cracked and splintered inside sealed box."
    },
    {
        "id": "PRD-EAR-BUDS",
        "sku": "ELEC-AUD-NORD2",
        "title": "OnePlus Nord Buds 2r TWS Earbuds",
        "category": "Electronics",
        "price": 1999.0,
        "variant": "Deep Grey / 38hr Battery / 12.4mm Drivers",
        "weight_grams": 180,
        "category_avg_return_rate": 0.06,
        "bg_color": (17, 24, 39),
        "primary_color": (239, 68, 68),
        "icon_type": "earbuds",
        "defect_type": "earbuds_burnt_pin",
        "defect_title": "Burnt Connector & Right Bud Dead",
        "defect_desc": "Right earbud charging contact has burnt carbon marks and will not hold charge."
    },
    {
        "id": "PRD-CHG-65W",
        "sku": "ELEC-ACC-GAN65",
        "title": "Portronics 65W GaN Fast Wall Charger",
        "category": "Electronics",
        "price": 1499.0,
        "variant": "Dual Type-C + USB-A / White",
        "weight_grams": 210,
        "category_avg_return_rate": 0.05,
        "bg_color": (30, 41, 59),
        "primary_color": (34, 197, 94),
        "icon_type": "charger",
        "defect_type": "charger_melted_pin",
        "defect_title": "Melted Outer Casing & Loose Pin",
        "defect_desc": "Plug pin is bent sideways with discolored plastic melting near the base."
    },

    # --- CLOTHING & FASHION ---
    {
        "id": "PRD-JNS-LEVI",
        "sku": "FASH-JNS-511-32",
        "title": "Levi's Men's 511 Slim Fit Stretch Jeans",
        "category": "Clothing",
        "price": 2899.0,
        "variant": "32W x 32L / Dark Indigo Blue",
        "weight_grams": 620,
        "category_avg_return_rate": 0.28,
        "bg_color": (15, 28, 48),
        "primary_color": (96, 165, 250),
        "icon_type": "jeans",
        "defect_type": "jeans_ripped_seam",
        "defect_title": "Split Inseam Seam & Broken Zipper",
        "defect_desc": "Major stitching split along inner thigh and zipper teeth jammed out of alignment."
    },
    {
        "id": "PRD-KRT-W",
        "sku": "FASH-KRT-W-M",
        "title": "W for Woman Embroidered Chanderi Kurta",
        "category": "Clothing",
        "price": 1799.0,
        "variant": "Size M (Bust 36) / Royal Maroon",
        "weight_grams": 320,
        "category_avg_return_rate": 0.25,
        "bg_color": (69, 10, 10),
        "primary_color": (244, 63, 94),
        "icon_type": "kurta",
        "defect_type": "kurta_ink_stain",
        "defect_title": "Chemical Ink Stain Across Front Placket",
        "defect_desc": "Large dark purple permanent stain across central embroidery work right out of the plastic bag."
    },
    {
        "id": "PRD-SHRT-ALLEN",
        "sku": "FASH-SHRT-ALLEN-40",
        "title": "Allen Solly Formal Oxford Slim Shirt",
        "category": "Clothing",
        "price": 1599.0,
        "variant": "Size 40 / Sky Blue / 100% Cotton",
        "weight_grams": 280,
        "category_avg_return_rate": 0.22,
        "bg_color": (30, 58, 138),
        "primary_color": (147, 197, 253),
        "icon_type": "shirt",
        "defect_type": "shirt_missing_buttons",
        "defect_title": "Missing Front Buttons & Frayed Cuff",
        "defect_desc": "Two middle buttons are completely missing with loose torn threads and frayed wrist cuff."
    },
    {
        "id": "PRD-SHO-NIKE",
        "sku": "FASH-FTW-PEG40",
        "title": "Nike Air Zoom Pegasus 40 Running Shoes",
        "category": "Clothing",
        "price": 4495.0,
        "variant": "UK 9 / Wolf Grey & Electric Volt",
        "weight_grams": 740,
        "category_avg_return_rate": 0.24,
        "bg_color": (20, 20, 20),
        "primary_color": (234, 179, 8),
        "icon_type": "shoes",
        "defect_type": "shoes_sole_detached",
        "defect_title": "Sole Detachment on Right Heel",
        "defect_desc": "Outsole glue separated from midsole foam by 2 inches right out of box."
    },

    # --- FMCG / GROCERY / CONSUMABLES ---
    {
        "id": "PRD-HNY-DBR",
        "sku": "FMCG-GRC-HNY1KG",
        "title": "Dabur 100% Pure Organic Forest Honey (1kg)",
        "category": "FMCG",
        "price": 399.0,
        "variant": "1kg Glass Jar / Squeezy Lid",
        "weight_grams": 1350,
        "category_avg_return_rate": 0.07,
        "bg_color": (67, 40, 10),
        "primary_color": (245, 158, 11),
        "icon_type": "honey",
        "defect_type": "honey_jar_shattered",
        "defect_title": "Glass Jar Shattered & Leaked in Carton",
        "defect_desc": "Bottom of heavy glass jar broken into fragments during transit. Honey soaked into entire outer box."
    },
    {
        "id": "PRD-OIL-BORG",
        "sku": "FMCG-GRC-OIL1L",
        "title": "Borges Extra Virgin Olive Oil (1 Litre)",
        "category": "FMCG",
        "price": 949.0,
        "variant": "1 Litre Glass Bottle / Cold Extracted",
        "weight_grams": 1450,
        "category_avg_return_rate": 0.08,
        "bg_color": (20, 40, 20),
        "primary_color": (132, 204, 22),
        "icon_type": "oil",
        "defect_type": "oil_crushed_cap",
        "defect_title": "Crushed Metal Cap & Broken Tamper Ring",
        "defect_desc": "Metal pour spout dented inwards, safety seal ring popped open with oil leakage."
    },
    {
        "id": "PRD-PROT-MB",
        "sku": "FMCG-NUT-WHEY1KG",
        "title": "MuscleBlaze Biozyme Whey Protein (1kg)",
        "category": "FMCG",
        "price": 2299.0,
        "variant": "1kg / Rich Chocolate Flavor",
        "weight_grams": 1200,
        "category_avg_return_rate": 0.05,
        "bg_color": (31, 41, 55),
        "primary_color": (249, 115, 22),
        "icon_type": "protein",
        "defect_type": "protein_broken_seal",
        "defect_title": "Inner Aluminum Foil Seal Torn Open",
        "defect_desc": "Under-cap induction heat seal arrived slit open. Powder has clumped with moisture."
    },
    {
        "id": "PRD-SHMP-LOR",
        "sku": "FMCG-PC-SHMP1L",
        "title": "L'Oreal Paris Total Repair 5 Shampoo (1000ml)",
        "category": "FMCG",
        "price": 699.0,
        "variant": "1 Litre Pump Bottle / Damaged Hair",
        "weight_grams": 1120,
        "category_avg_return_rate": 0.06,
        "bg_color": (55, 48, 163),
        "primary_color": (192, 132, 252),
        "icon_type": "shampoo",
        "defect_type": "shampoo_pump_snapped",
        "defect_title": "Dispenser Pump Snapped & Liquid Spilled",
        "defect_desc": "Plastic nozzle pump snapped off at neck during handling. Half bottle liquid leaked inside packaging."
    }
]

def draw_product_illustration(draw, icon_type, x, y, width, height, color):
    """Draws recognizable product iconography and shapes."""
    if icon_type == "tv":
        # Draw TV frame and stand
        draw.rectangle([x, y, x + width, y + height - 20], outline=color, width=3, fill=(10, 15, 25))
        # Screen inner glow
        draw.rectangle([x + 6, y + 6, x + width - 6, y + height - 26], fill=(15, 23, 42))
        # TV stand base
        stand_mid = x + width // 2
        draw.polygon([(stand_mid - 25, y + height), (stand_mid + 25, y + height), (stand_mid + 10, y + height - 20), (stand_mid - 10, y + height - 20)], fill=(100, 116, 139))
    elif icon_type == "phone":
        # Draw curved smartphone outline
        draw.rounded_rectangle([x + 25, y, x + width - 25, y + height], radius=14, outline=color, width=3, fill=(15, 20, 30))
        # Camera notch / island
        draw.rounded_rectangle([x + width//2 - 20, y + 8, x + width//2 + 20, y + 18], radius=5, fill=color)
        # Triple camera bump on back
        draw.rounded_rectangle([x + 35, y + 25, x + 75, y + 90], radius=8, outline=(70, 80, 100), width=2, fill=(20, 25, 40))
        draw.ellipse([x + 42, y + 32, x + 68, y + 52], outline=color, width=2)
        draw.ellipse([x + 42, y + 60, x + 68, y + 80], outline=color, width=2)
    elif icon_type == "earbuds":
        # Draw charging case and earbuds
        draw.rounded_rectangle([x + 10, y + 25, x + width - 10, y + height - 10], radius=20, outline=color, width=3, fill=(15, 20, 35))
        # LED indicator
        draw.ellipse([x + width//2 - 4, y + height - 30, x + width//2 + 4, y + height - 22], fill=(34, 197, 94))
        # Left and right bud tops
        draw.ellipse([x + 28, y + 5, x + 62, y + 35], fill=color)
        draw.ellipse([x + width - 62, y + 5, x + width - 28, y + 35], fill=color)
    elif icon_type == "charger":
        # Draw GaN wall adapter block
        draw.rounded_rectangle([x + 20, y + 20, x + width - 20, y + height], radius=8, outline=color, width=3, fill=(20, 30, 45))
        # Two wall pins sticking up
        draw.rectangle([x + 40, y, x + 52, y + 20], fill=(148, 163, 184))
        draw.rectangle([x + width - 52, y, x + width - 40, y + 20], fill=(148, 163, 184))
        # USB-C port slots
        draw.rounded_rectangle([x + width//2 - 16, y + 40, x + width//2 + 16, y + 52], radius=4, fill=(56, 189, 248))
        draw.rounded_rectangle([x + width//2 - 16, y + 65, x + width//2 + 16, y + 77], radius=4, fill=(56, 189, 248))
    elif icon_type == "jeans":
        # Draw denim jeans silhouette
        points = [
            (x + 15, y), (x + width - 15, y), # waist
            (x + width - 10, y + height), (x + width//2 + 5, y + height), # right leg
            (x + width//2, y + 45), # crotch
            (x + width//2 - 5, y + height), (x + 10, y + height) # left leg
        ]
        draw.polygon(points, outline=color, fill=(25, 45, 80))
        # Pockets and zipper fly
        draw.line([(x + width//2, y), (x + width//2, y + 42)], fill=(217, 119, 6), width=2)
        draw.arc([x + 20, y + 5, x + 45, y + 35], 0, 90, fill=(217, 119, 6), width=2)
        draw.arc([x + width - 45, y + 5, x + width - 20, y + 35], 90, 180, fill=(217, 119, 6), width=2)
    elif icon_type == "kurta" or icon_type == "shirt":
        # Draw shirt/kurta silhouette
        points = [
            (x + width//2 - 20, y), (x + 20, y + 25), (x + 35, y + 50), (x + 30, y + height),
            (x + width - 30, y + height), (x + width - 35, y + 50), (x + width - 20, y + 25), (x + width//2 + 20, y)
        ]
        draw.polygon(points, outline=color, fill=(35, 20, 45) if icon_type == "kurta" else (25, 40, 75))
        # Collar and placket
        draw.polygon([(x + width//2 - 18, y), (x + width//2, y + 22), (x + width//2 + 18, y)], fill=color)
        draw.line([(x + width//2, y + 22), (x + width//2, y + height - 20)], fill=color, width=2)
    elif icon_type == "shoes":
        # Draw sports shoe silhouette
        points = [
            (x + 10, y + height - 10), (x + 10, y + 40), (x + 35, y + 25), (x + 75, y + 35),
            (x + width - 15, y + 60), (x + width - 5, y + height - 10)
        ]
        draw.polygon(points, outline=color, fill=(30, 30, 30))
        # Sole bottom layer
        draw.rectangle([x + 5, y + height - 15, x + width, y + height], fill=(234, 179, 8))
        # Swoosh / curve accent
        draw.arc([x + 25, y + 40, x + 85, y + 80], 30, 160, fill=color, width=3)
    elif icon_type == "honey" or icon_type == "oil":
        # Draw jar or bottle
        is_jar = icon_type == "honey"
        draw.rounded_rectangle([x + 20, y + (25 if is_jar else 45), x + width - 20, y + height], radius=10, outline=color, width=3, fill=(60, 40, 15) if is_jar else (25, 45, 20))
        # Neck and cap
        draw.rectangle([x + width//2 - (25 if is_jar else 14), y, x + width//2 + (25 if is_jar else 14), y + (25 if is_jar else 45)], fill=(217, 119, 6) if is_jar else (200, 200, 200))
        # Honey comb / Olive label
        draw.rounded_rectangle([x + 32, y + 55, x + width - 32, y + height - 25], radius=6, fill=(245, 158, 11) if is_jar else (101, 163, 13))
    elif icon_type == "protein":
        # Draw protein powder tub
        draw.rounded_rectangle([x + 15, y + 30, x + width - 15, y + height], radius=12, outline=color, width=3, fill=(20, 25, 35))
        # Big screw lid
        draw.rectangle([x + 22, y + 8, x + width - 22, y + 30], fill=(249, 115, 22))
        # High impact label
        draw.rectangle([x + 20, y + 50, x + width - 20, y + 95], fill=(234, 88, 12))
    elif icon_type == "shampoo":
        # Draw tall pump bottle
        draw.rounded_rectangle([x + 25, y + 40, x + width - 25, y + height], radius=10, outline=color, width=3, fill=(40, 30, 80))
        # Pump head and spout
        draw.rectangle([x + width//2 - 6, y + 20, x + width//2 + 6, y + 40], fill=(200, 200, 200))
        draw.polygon([(x + width//2 - 20, y + 10), (x + width//2 + 15, y + 10), (x + width//2 + 6, y + 22), (x + width//2 - 15, y + 22)], fill=(220, 220, 220))

def draw_damage_overlay(draw, defect_type, x, y, width, height):
    """Draws realistic defect patterns over the image (cracks, tears, stains, leaks)."""
    if "cracked" in defect_type or "shattered" in defect_type:
        # Realistic spiderweb glass fracture pattern
        cx = x + width // 2 + random.randint(-20, 30)
        cy = y + height // 2 + random.randint(-20, 20)
        # Impact epicenter point
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(255, 255, 255))
        # Branching jagged fracture lines
        for angle in range(0, 360, 30):
            rad = np.radians(angle + random.randint(-10, 10))
            cur_x, cur_y = cx, cy
            dist = random.randint(50, 140)
            steps = 5
            for step in range(steps):
                next_x = cur_x + int((dist / steps) * np.cos(rad)) + random.randint(-8, 8)
                next_y = cur_y + int((dist / steps) * np.sin(rad)) + random.randint(-8, 8)
                draw.line([(cur_x, cur_y), (next_x, next_y)], fill=(255, 255, 255), width=2)
                # Small sub-branches
                if step % 2 == 1:
                    bx = next_x + random.randint(-18, 18)
                    by = next_y + random.randint(-18, 18)
                    draw.line([(next_x, next_y), (bx, by)], fill=(200, 230, 255), width=1)
                cur_x, cur_y = next_x, next_y

    elif "ripped" in defect_type or "detached" in defect_type or "seam" in defect_type:
        # Torn fabric rip with loose thread stitches
        rx = x + width // 2 - 20
        ry = y + height // 2 - 30
        draw.polygon([
            (rx, ry), (rx + 8, ry + 20), (rx - 4, ry + 40), (rx + 12, ry + 65),
            (rx + 24, ry + 55), (rx + 15, ry + 35), (rx + 22, ry + 15), (rx + 10, ry)
        ], fill=(15, 10, 20))
        # Broken white/yellow thread strands
        for i in range(ry, ry + 60, 6):
            draw.line([(rx - 6, i), (rx + 22, i + random.randint(-4, 4))], fill=(255, 255, 255), width=1)

    elif "stain" in defect_type or "ink" in defect_type:
        # Dark chemical stain splatter
        sx = x + width // 2
        sy = y + height // 2
        draw.ellipse([sx - 35, sy - 25, sx + 35, sy + 25], fill=(30, 10, 50, 220))
        # Small splatter droplets
        for _ in range(8):
            dx = sx + random.randint(-55, 55)
            dy = sy + random.randint(-45, 45)
            r = random.randint(3, 8)
            draw.ellipse([dx - r, dy - r, dx + r, dy + r], fill=(20, 5, 40))

    elif "shattered" in defect_type or "leaked" in defect_type or "spilled" in defect_type:
        # Liquid spill puddle at the base
        draw.ellipse([x + 10, y + height - 35, x + width - 10, y + height + 5], fill=(217, 119, 6) if "honey" in defect_type else (132, 204, 22) if "oil" in defect_type else (240, 240, 255))
        # Jagged crack lines through jar/bottle
        draw.line([(x + 35, y + 40), (x + width//2, y + height - 20)], fill=(255, 255, 255), width=3)
        draw.line([(x + width//2, y + height - 20), (x + width - 30, y + 60)], fill=(255, 255, 255), width=2)

    elif "broken_seal" in defect_type or "pump_snapped" in defect_type or "burnt" in defect_type:
        # Broken seal / snapped top
        draw.rectangle([x + width//2 - 25, y + 10, x + width//2 + 25, y + 45], fill=(225, 29, 72))
        draw.line([(x + width//2 - 20, y + 15), (x + width//2 + 20, y + 40)], fill=(255, 255, 255), width=3)
        draw.line([(x + width//2 + 20, y + 15), (x + width//2 - 20, y + 40)], fill=(255, 255, 255), width=3)

def generate_catalog_image(prod, filepath):
    """Generates official e-commerce catalog image (Amazon / Flipkart layout)."""
    img = Image.new("RGB", (600, 450), color=prod["bg_color"])
    draw = ImageDraw.Draw(img)

    # Clean ecommerce backdrop grid
    draw.rectangle([15, 15, 585, 435], outline=(255, 255, 255, 40), width=1)
    
    # Category badge
    cat_colors = {
        "Electronics": (14, 165, 233),
        "Clothing": (236, 72, 153),
        "FMCG": (245, 158, 11)
    }
    badge_bg = cat_colors.get(prod["category"], (99, 102, 241))
    draw.rounded_rectangle([30, 30, 160, 58], radius=6, fill=badge_bg)
    draw.text((45, 38), prod["category"].upper(), fill=(255, 255, 255))

    # Product Title & Specs
    draw.text((30, 80), prod["title"][:32], fill=(255, 255, 255))
    if len(prod["title"]) > 32:
        draw.text((30, 105), prod["title"][32:64], fill=(203, 213, 225))
    draw.text((30, 140), f"Price: ₹{prod['price']:,.0f} | SKU: {prod['sku']}", fill=prod["primary_color"])
    draw.text((30, 165), f"Variant: {prod['variant']}", fill=(148, 163, 184))

    # Draw Central Product Visual
    draw_product_illustration(draw, prod["icon_type"], 340, 160, 200, 220, prod["primary_color"])

    # Bottom Amazon / Flipkart style trust footer
    draw.line([(30, 395), (570, 395)], fill=(51, 65, 85), width=1)
    draw.text((35, 410), "FULFILLED BY AMAZON / FLIPKART ASSURED", fill=(148, 163, 184))
    draw.text((400, 410), "GENUINE 100% BRAND NEW", fill=(52, 211, 153))

    img.save(filepath, "jpeg", quality=95)

def generate_delivery_photo(prod, filepath, courier="Delhivery Fast"):
    """Generates courier delivery doorstep photo with intact packaging and POD stamp."""
    img = Image.new("RGB", (600, 450), color=(20, 30, 45))
    draw = ImageDraw.Draw(img)

    # Simulated doorstep / wooden floor texture
    for line_y in range(0, 450, 40):
        draw.line([(0, line_y), (600, line_y)], fill=(30, 41, 59), width=1)

    # Sealed cardboard delivery carton
    draw.rounded_rectangle([120, 90, 480, 380], radius=8, fill=(180, 130, 80), outline=(130, 90, 50), width=2)
    # Tamper-evident packaging tape across box
    draw.rectangle([120, 220, 480, 255], fill=(217, 119, 6))
    draw.text((140, 230), "SECURITY SEAL CHECK BEFORE ACCEPTING • DO NOT ACCEPT IF TORN", fill=(255, 255, 255))

    # Delivery label on box
    draw.rectangle([150, 110, 310, 210], fill=(255, 255, 255))
    draw.text((160, 120), f"COURIER: {courier.upper()}", fill=(15, 23, 42))
    draw.text((160, 140), f"AWB: 981244091244", fill=(71, 85, 105))
    draw.text((160, 160), f"ITEM: {prod['sku']}", fill=(15, 23, 42))
    draw.text((160, 180), f"WT: {prod['weight_grams']}g [MATCHED]", fill=(22, 101, 52))

    # Big Green Stamp: DELIVERED & OTP VERIFIED
    draw.rounded_rectangle([320, 300, 560, 370], radius=8, fill=(16, 185, 129))
    draw.text((340, 315), "DELIVERY POD VERIFIED", fill=(255, 255, 255))
    draw.text((340, 340), "OTP SIGNATURE: 8941 • GPS MATCHED", fill=(240, 253, 250))

    img.save(filepath, "jpeg", quality=90)

def generate_defect_photo(prod, filepath, is_tampered=False):
    """
    Generates realistic damaged product photo submitted by customer for refund criteria.
    Includes realistic damage overlays and genuine camera EXIF metadata (or Photoshop if tampered).
    """
    img = Image.new("RGB", (600, 450), color=prod["bg_color"])
    draw = ImageDraw.Draw(img)

    # Draw household floor background
    draw.rectangle([0, 0, 600, 450], fill=(25, 30, 40))
    for i in range(0, 600, 50):
        draw.line([(i, 0), (i, 450)], fill=(35, 40, 52), width=1)

    # Red Damage Alert Banner
    draw.rounded_rectangle([25, 20, 575, 70], radius=8, fill=(225, 29, 72))
    draw.text((40, 30), "CUSTOMER CLAIM DEFECT PHOTO (SUBMITTED FOR REFUND)", fill=(255, 255, 255))
    draw.text((40, 50), f"ISSUE: {prod['defect_title'].upper()}", fill=(254, 205, 211))

    # Draw product illustration in center
    draw_product_illustration(draw, prod["icon_type"], 180, 110, 240, 260, prod["primary_color"])

    # Apply specific realistic defect overlay (cracked glass, torn seam, leak, broken seal)
    draw_damage_overlay(draw, prod["defect_type"], 180, 110, 240, 260)

    # Defect Callout Box
    draw.rounded_rectangle([30, 390, 570, 435], radius=6, fill=(15, 23, 42), outline=(225, 29, 72), width=1)
    draw.text((45, 405), f"Inspection Telemetry: {prod['defect_desc'][:75]}...", fill=(241, 245, 249))

    # Embed camera EXIF
    if is_tampered:
        # Software edited tag
        exif_dict = {
            "0th": {
                piexif.ImageIFD.Make: b"Apple",
                piexif.ImageIFD.Model: b"iPhone 15 Pro",
                piexif.ImageIFD.Software: b"Adobe Photoshop 2024 (Windows)",
                piexif.ImageIFD.DateTime: b"2026:11:19 14:22:10"
            },
            "Exif": {
                piexif.ExifIFD.DateTimeOriginal: b"2026:11:19 14:22:10"
            }
        }
    else:
        # Genuine phone camera
        exif_dict = {
            "0th": {
                piexif.ImageIFD.Make: b"Samsung",
                piexif.ImageIFD.Model: b"Galaxy S23",
                piexif.ImageIFD.Software: b"OneUI 6.1 Camera",
                piexif.ImageIFD.DateTime: b"2026:11:20 11:35:10"
            },
            "Exif": {
                piexif.ExifIFD.DateTimeOriginal: b"2026:11:20 11:35:10"
            }
        }

    exif_bytes = piexif.dump(exif_dict)
    img.save(filepath, "jpeg", quality=90, exif=exif_bytes)

def generate_all_assets():
    """Generates all images across Electronics, Clothing, and FMCG."""
    manifest = []
    for prod in PRODUCTS:
        cat_file = f"cat_{prod['id'].lower()}.jpg"
        del_file = f"del_{prod['id'].lower()}.jpg"
        def_file = f"defect_{prod['id'].lower()}.jpg"

        cat_path = os.path.join(CATALOG_DIR, cat_file)
        del_path = os.path.join(DELIVERY_DIR, del_file)
        def_path = os.path.join(DEFECTS_DIR, def_file)

        generate_catalog_image(prod, cat_path)
        generate_delivery_photo(prod, del_path)
        generate_defect_photo(prod, def_path, is_tampered=(prod["id"] == "PRD-PHN-S23"))

        manifest.append({
            "product": prod,
            "catalog_url": f"/static/catalog/{cat_file}",
            "delivery_url": f"/static/delivery/{del_file}",
            "defect_url": f"/static/defects/{def_file}"
        })

    print(f"Generated {len(manifest)} comprehensive Amazon/Flipkart style product suites (Catalog + Delivery + Defect)!")
    return manifest

if __name__ == "__main__":
    generate_all_assets()
