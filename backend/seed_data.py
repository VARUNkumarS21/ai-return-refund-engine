"""
Comprehensive E-Commerce Seed Engine for Amazon/Flipkart Multi-Category Returns.
Populates customers, products (Electronics, Clothing, FMCG), sample orders,
and initial demo claims with realistic damage telemetry.
"""

import os
import json
import random
from datetime import datetime
from backend.database import init_db, get_db, save_return_and_case
from backend.image_forensics import compute_phash
from backend.network_graph import network_graph
from backend.generate_ecommerce_assets import PRODUCTS, generate_all_assets

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
CATALOG_DIR = os.path.join(STATIC_DIR, "catalog")
DELIVERY_DIR = os.path.join(STATIC_DIR, "delivery")
DEFECTS_DIR = os.path.join(STATIC_DIR, "defects")

def seed_database():
    """Seeds the full Amazon/Flipkart catalog and demo cases across Electronics, Clothing, FMCG."""
    init_db()
    conn = get_db()
    cursor = conn.cursor()

    # Clear previous records
    cursor.execute("DELETE FROM return_requests")
    cursor.execute("DELETE FROM case_files")
    cursor.execute("DELETE FROM orders")
    cursor.execute("DELETE FROM products")
    cursor.execute("DELETE FROM users")
    cursor.execute("DELETE FROM image_hashes")
    cursor.execute("DELETE FROM feedback_logs")
    conn.commit()

    # 1. Seed Customer Personas
    users_data = [
        {
            "id": "USR-101",
            "name": "Ananya Sharma",
            "email": "ananya.sharma@gmail.com",
            "phone": "+91 98201 44512",
            "role": "customer",
            "ltv": 52400.0,
            "return_count": 1,
            "order_count": 22,
            "device_fingerprint": "DEV-ANANYA-IPH14",
            "address": "Flat 402, Green Acres, Powai, Mumbai",
            "pincode": "400076",
            "created_at": "2024-03-15T10:00:00"
        },
        {
            "id": "USR-102",
            "name": "Vikram Malhotra",
            "email": "vikram.m.tech@yahoo.com",
            "phone": "+91 97110 88231",
            "role": "customer",
            "ltv": 98990.0,
            "return_count": 4,
            "order_count": 5,
            "device_fingerprint": "DEV-RING-SHARED-X9",
            "address": "House 14B, Sector 62, Noida",
            "pincode": "201301",
            "created_at": "2026-11-01T12:00:00"
        },
        {
            "id": "USR-103",
            "name": "Rajesh Menon",
            "email": "rajesh.menon@outlook.com",
            "phone": "+91 94470 12399",
            "role": "customer",
            "ltv": 78500.0,
            "return_count": 2,
            "order_count": 16,
            "device_fingerprint": "DEV-RAJESH-MACB",
            "address": "Villa 9, Palm Meadows, Whitefield, Bengaluru",
            "pincode": "560066",
            "created_at": "2024-08-20T14:30:00"
        },
        {
            "id": "USR-104",
            "name": "Rohan Gupta (Ring Syndicate)",
            "email": "rohan.quickdeals@gmail.com",
            "phone": "+91 97110 88231",
            "role": "customer",
            "ltv": 1999.0,
            "return_count": 5,
            "order_count": 5,
            "device_fingerprint": "DEV-RING-SHARED-X9",
            "address": "Flat 3A, Sector 62, Noida",
            "pincode": "201301",
            "created_at": "2026-09-10T11:00:00"
        },
        {
            "id": "USR-105",
            "name": "Pooja Verma",
            "email": "pooja.v@hotmail.com",
            "phone": "+91 98190 33411",
            "role": "customer",
            "ltv": 24500.0,
            "return_count": 2,
            "order_count": 10,
            "device_fingerprint": "DEV-POOJA-SAMS22",
            "address": "401 Lakeview, Banjara Hills, Hyderabad",
            "pincode": "500034",
            "created_at": "2025-01-12T09:15:00"
        }
    ]

    for u in users_data:
        cursor.execute("""
        INSERT INTO users (id, name, email, phone, role, ltv, return_count, order_count, device_fingerprint, address, pincode, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (u["id"], u["name"], u["email"], u["phone"], u["role"], u["ltv"], u["return_count"], u["order_count"], u["device_fingerprint"], u["address"], u["pincode"], u["created_at"]))
        network_graph.register_user(u["id"], u)

    # 2. Seed All 12 Multi-Category Products
    for p in PRODUCTS:
        cat_url = f"/static/catalog/cat_{p['id'].lower()}.jpg"
        cursor.execute("""
        INSERT INTO products (id, sku, title, category, price, variant, weight_grams, catalog_image_url, category_avg_return_rate)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            p["id"], p["sku"], p["title"], p["category"], p["price"], p["variant"],
            p["weight_grams"], cat_url, p["category_avg_return_rate"]
        ))

    # 3. Seed Realistic Customer Orders (Amazon / Flipkart Style)
    orders_data = [
        # Customer 1: Ananya Sharma (Diverse basket: FMCG, Electronics, Clothing)
        {
            "id": "ORD-1001",
            "user_id": "USR-101",
            "product_id": "PRD-HNY-DBR",  # Honey jar ₹399 (FMCG)
            "status": "Delivered",
            "ordered_at": "2026-11-18T10:15:00",
            "delivered_at": "2026-11-20T14:30:00",
            "dispatch_weight_grams": 1380,
            "return_weight_grams": 1375,
            "courier_name": "Delhivery Fast",
            "pincode": "400076",
            "otp_verified": 1,
            "gps_delivery_match": 1
        },
        {
            "id": "ORD-1002",
            "user_id": "USR-101",
            "product_id": "PRD-EAR-BUDS",  # Earbuds ₹1,999 (Electronics)
            "status": "Delivered",
            "ordered_at": "2026-11-15T09:20:00",
            "delivered_at": "2026-11-17T11:45:00",
            "dispatch_weight_grams": 190,
            "return_weight_grams": 188,
            "courier_name": "BlueDart Express",
            "pincode": "400076",
            "otp_verified": 1,
            "gps_delivery_match": 1
        },
        {
            "id": "ORD-1003",
            "user_id": "USR-101",
            "product_id": "PRD-KRT-W",  # Kurta ₹1,799 (Clothing)
            "status": "Delivered",
            "ordered_at": "2026-11-12T16:40:00",
            "delivered_at": "2026-11-14T15:20:00",
            "dispatch_weight_grams": 330,
            "return_weight_grams": 330,
            "courier_name": "Shadowfax",
            "pincode": "400076",
            "otp_verified": 1,
            "gps_delivery_match": 1
        },
        {
            "id": "ORD-1004",
            "user_id": "USR-101",
            "product_id": "PRD-SHMP-LOR",  # Shampoo ₹699 (FMCG)
            "status": "Delivered",
            "ordered_at": "2026-11-08T11:10:00",
            "delivered_at": "2026-11-10T13:00:00",
            "dispatch_weight_grams": 1150,
            "return_weight_grams": 1150,
            "courier_name": "Delhivery Fast",
            "pincode": "400076",
            "otp_verified": 1,
            "gps_delivery_match": 1
        },

        # Customer 2: Vikram Malhotra (High Value Electronics)
        {
            "id": "ORD-2001",
            "user_id": "USR-102",
            "product_id": "PRD-TV-55",  # Samsung 55" TV ₹44,990
            "status": "Delivered",
            "ordered_at": "2026-11-17T14:00:00",
            "delivered_at": "2026-11-19T18:15:00",
            "dispatch_weight_grams": 14200,
            "return_weight_grams": 14190,
            "courier_name": "Delhivery Fast",
            "pincode": "201301",
            "otp_verified": 1,
            "gps_delivery_match": 1
        },
        {
            "id": "ORD-2002",
            "user_id": "USR-102",
            "product_id": "PRD-PHN-S23",  # Galaxy S23 ₹54,999 (High Fraud Risk with Tampered Photo)
            "status": "Delivered",
            "ordered_at": "2026-11-16T16:00:00",
            "delivered_at": "2026-11-18T12:30:00",
            "dispatch_weight_grams": 450,
            "return_weight_grams": 110,  # 340g delta (empty box / swap)
            "courier_name": "Delhivery Fast",
            "pincode": "201301",
            "otp_verified": 1,
            "gps_delivery_match": 1
        },

        # Customer 3: Rajesh Menon (High LTV Fashion / Footwear)
        {
            "id": "ORD-3001",
            "user_id": "USR-103",
            "product_id": "PRD-SHO-NIKE",  # Nike Pegasus 40 ₹4,495 (Clothing/Shoes)
            "status": "Delivered",
            "ordered_at": "2026-11-16T12:00:00",
            "delivered_at": "2026-11-19T17:10:00",
            "dispatch_weight_grams": 745,
            "return_weight_grams": 740,
            "courier_name": "BlueDart Express",
            "pincode": "560066",
            "otp_verified": 1,
            "gps_delivery_match": 1
        },
        {
            "id": "ORD-3002",
            "user_id": "USR-103",
            "product_id": "PRD-JNS-LEVI",  # Levi's Jeans ₹2,899 (Clothing)
            "status": "Delivered",
            "ordered_at": "2026-11-10T14:30:00",
            "delivered_at": "2026-11-13T16:00:00",
            "dispatch_weight_grams": 630,
            "return_weight_grams": 630,
            "courier_name": "BlueDart Express",
            "pincode": "560066",
            "otp_verified": 1,
            "gps_delivery_match": 1
        },
        {
            "id": "ORD-3003",
            "user_id": "USR-103",
            "product_id": "PRD-PROT-MB",  # Whey Protein ₹2,299 (FMCG)
            "status": "Delivered",
            "ordered_at": "2026-11-05T10:00:00",
            "delivered_at": "2026-11-08T12:00:00",
            "dispatch_weight_grams": 1220,
            "return_weight_grams": 1220,
            "courier_name": "Delhivery Fast",
            "pincode": "560066",
            "otp_verified": 1,
            "gps_delivery_match": 1
        }
    ]

    for o in orders_data:
        del_url = f"/static/delivery/del_{o['product_id'].lower()}.jpg"
        cursor.execute("""
        INSERT INTO orders (id, user_id, product_id, status, ordered_at, delivered_at, delivery_photo_url, dispatch_weight_grams, return_weight_grams, courier_name, pincode, otp_verified, gps_delivery_match)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (o["id"], o["user_id"], o["product_id"], o["status"], o["ordered_at"], o["delivered_at"], del_url, o["dispatch_weight_grams"], o["return_weight_grams"], o["courier_name"], o["pincode"], o["otp_verified"], o["gps_delivery_match"]))

    conn.commit()

    # 4. Pre-seed Active Return Requests for Demo Scenarios

    # --- DEMO CASE 1: FMCG (HONEST LEAKED HONEY JAR - AUTO-APPROVED ₹399) ---
    def_url_1 = "/static/defects/defect_prd-hny-dbr.jpg"
    h1 = compute_phash(os.path.join(STATIC_DIR, "defects", "defect_prd-hny-dbr.jpg"))
    c1_ret = {
        "id": "RET-4001",
        "order_id": "ORD-1001",
        "user_id": "USR-101",
        "reason_category": "damaged",
        "customer_message": "Dabur Honey glass jar arrived shattered inside the bubble wrap, poora honey cardboard box me leak ho gaya. Please refund.",
        "uploaded_image_urls": [def_url_1],
        "preferred_resolution": "refund",
        "status": "auto_approved",
        "created_at": "2026-11-20T15:10:00",
        "updated_at": "2026-11-20T15:10:03"
    }
    c1_case = {
        "parsed_claim_json": {
            "language": "Hinglish (Hindi-English blend)",
            "structured_claim_type": "damaged",
            "sentiment": "polite",
            "urgency": "normal",
            "is_template_copy_paste": False,
            "template_similarity": 0.04,
            "summary": "Customer claims shattered glass honey jar with liquid leakage in outer box."
        },
        "forensics_json": {
            "exif": {
                "status": "verified",
                "message": "Original camera metadata intact",
                "camera": "Samsung Galaxy S23",
                "software": "OneUI 6.1 Camera",
                "datetime": "2026-11-20 15:05:12",
                "is_tampered": False,
                "is_stripped": False
            },
            "phash": h1,
            "reuse": {"is_reused": False, "min_hamming_distance": 26},
            "product_match_score": 0.94,
            "tamper_risk_score": 0.04
        },
        "risk_score": 0.05,
        "expected_cost_json": {
            "refund_value": 399.0,
            "p_fraud": 0.05,
            "reverse_shipping_cost": 115.0,
            "review_cost": 140.0,
            "churn_cost_risk": 3982.4,
            "cost_approve": 134.95,
            "cost_investigate": 4122.4,
            "cost_keep_item": 19.95,
            "recommended_action": "auto_approve",
            "rationale": "Cost(Approve) = ₹135 is 30x cheaper than risking ₹4,122 customer churn friction on a ₹52,400 LTV loyal buyer. Keep-item refund processed."
        },
        "supporting_evidence": [
            "High-trust VIP buyer (LTV ₹52,400, 22 past orders, 4.5% return rate vs FMCG norm 7.0%).",
            "Authentic camera EXIF verified from Samsung Galaxy S23 taken 5 minutes prior to return filing.",
            "Vision model verifies 94% consistency with Dabur Forest Honey jar showing glass fracture and liquid spill.",
            "Reverse logistics optimization: Product is broken glass liquid; return transit would cause courier mess. Auto-refund is optimal.",
            "Zero fraud network matches."
        ],
        "contradicting_evidence": [],
        "missing_evidence": [],
        "ai_recommendation": "auto_approve",
        "customer_safe_explanation": "Hi Ananya, we are so sorry about the damaged honey jar! We have processed a 100% instant refund of ₹399.00 to your original payment method. Please safely dispose of the broken glass—no return pickup needed."
    }
    save_return_and_case(c1_ret, c1_case, [h1])

    # --- DEMO CASE 2: HIGH-VALUE ELECTRONICS (CRACKED 55\" SMART TV - MANUAL REVIEW ₹44,990) ---
    def_url_2 = "/static/defects/defect_prd-tv-55.jpg"
    h2 = compute_phash(os.path.join(STATIC_DIR, "defects", "defect_prd-tv-55.jpg"))
    c2_ret = {
        "id": "RET-4002",
        "order_id": "ORD-2001",
        "user_id": "USR-102",
        "reason_category": "damaged",
        "customer_message": "TV open kiya to screen pe spiderweb crack dikha. Switch on karne pe vertical lines aa rahi hain aur panel dead hai. Courier wale ne box drop kiya tha lagta hai.",
        "uploaded_image_urls": [def_url_2],
        "preferred_resolution": "refund",
        "status": "manual_review",
        "created_at": "2026-11-20T16:40:00",
        "updated_at": "2026-11-20T16:40:02"
    }
    c2_case = {
        "parsed_claim_json": {
            "language": "Hinglish (Hindi-English blend)",
            "structured_claim_type": "damaged",
            "sentiment": "frustrated",
            "urgency": "high",
            "is_template_copy_paste": False,
            "template_similarity": 0.08,
            "summary": "Customer claims Samsung 55\" TV screen cracked with vertical distortion lines on initial unboxing."
        },
        "forensics_json": {
            "exif": {
                "status": "verified",
                "message": "Original camera metadata intact",
                "camera": "Samsung Galaxy S23",
                "software": "OneUI 6.1 Camera",
                "datetime": "2026-11-20 16:32:15",
                "is_tampered": False,
                "is_stripped": False
            },
            "phash": h2,
            "reuse": {"is_reused": False, "min_hamming_distance": 29},
            "product_match_score": 0.91,
            "tamper_risk_score": 0.12
        },
        "risk_score": 0.28,
        "expected_cost_json": {
            "refund_value": 44990.0,
            "p_fraud": 0.28,
            "reverse_shipping_cost": 420.0,
            "review_cost": 140.0,
            "churn_cost_risk": 5673.0,
            "cost_approve": 13017.2,
            "cost_investigate": 5813.0,
            "recommended_action": "manual_review",
            "rationale": "High-value electronic threshold (₹44,990). Cost(Investigate) is ₹5,813 vs ₹13,017 approving blindly. Technician unboxing inspection required before payout."
        },
        "supporting_evidence": [
            "Customer uploaded high-resolution photo clearly matching Samsung 55\" Crystal 4K frame and impact fracture pattern.",
            "Camera EXIF metadata genuine from Samsung Galaxy S23 taken 8 minutes prior to filing.",
            "Heavy appliance transit damage is consistent with high Delhivery damage rates on this pincode (201301)."
        ],
        "contradicting_evidence": [
            "High order value (₹44,990): High merchant liability threshold exceeds automated clearance limit.",
            "Customer account has elevated return rate (80.0% across 5 orders)."
        ],
        "missing_evidence": [
            "Mandatory brand technician unboxing certification or open-box delivery sign-off slip missing."
        ],
        "ai_recommendation": "manual_review",
        "customer_safe_explanation": "Hi Vikram, we have received your claim for the Samsung 55\" TV. Due to the high value of large appliances, a Samsung service engineer will visit your address within 24 hours to inspect the panel and stamp the replacement approval."
    }
    save_return_and_case(c2_ret, c2_case, [h2])

    # --- DEMO CASE 3: CLOTHING / FOOTWEAR (NIKE SHOE SOLE DETACHMENT - OFFER EXCHANGE ₹4,495) ---
    def_url_3 = "/static/defects/defect_prd-sho-nike.jpg"
    h3 = compute_phash(os.path.join(STATIC_DIR, "defects", "defect_prd-sho-nike.jpg"))
    c3_ret = {
        "id": "RET-4003",
        "order_id": "ORD-3001",
        "user_id": "USR-103",
        "reason_category": "damaged",
        "customer_message": "Dabba kholne par dekha ki right shoe ka heel sole detached hai (glue ukhda hua hai). Defective piece bheja hai. Can I get a replacement pair?",
        "uploaded_image_urls": [def_url_3],
        "preferred_resolution": "exchange",
        "status": "manual_review",
        "created_at": "2026-11-20T17:25:00",
        "updated_at": "2026-11-20T17:25:04"
    }
    c3_case = {
        "parsed_claim_json": {
            "language": "Hinglish (Hindi-English blend)",
            "structured_claim_type": "damaged",
            "sentiment": "polite",
            "urgency": "normal",
            "is_template_copy_paste": False,
            "template_similarity": 0.06,
            "summary": "Customer claims sole detachment on right heel of Nike Pegasus 40 and requests replacement pair."
        },
        "forensics_json": {
            "exif": {
                "status": "verified",
                "message": "Original camera metadata intact",
                "camera": "Samsung Galaxy S23",
                "software": "OneUI 6.1 Camera",
                "datetime": "2026-11-20 17:15:30",
                "is_tampered": False,
                "is_stripped": False
            },
            "phash": h3,
            "reuse": {"is_reused": False, "min_hamming_distance": 31},
            "product_match_score": 0.95,
            "tamper_risk_score": 0.05
        },
        "risk_score": 0.07,
        "expected_cost_json": {
            "refund_value": 4495.0,
            "p_fraud": 0.07,
            "reverse_shipping_cost": 115.0,
            "review_cost": 140.0,
            "churn_cost_risk": 5839.0,
            "cost_approve": 429.65,
            "cost_investigate": 5979.0,
            "cost_exchange": 197.20,
            "cost_keep_item": 314.65,
            "recommended_action": "offer_exchange",
            "rationale": "Customer LTV is ₹78,500. Offering free courier doorstep exchange costs only ₹197, retains ₹4,495 revenue, and eliminates ₹5,839 customer churn friction."
        },
        "supporting_evidence": [
            "Loyal customer with ₹78,500 LTV across 16 orders; return rate 12.5% well within footwear norm (24.0%).",
            "Customer actively opted for a replacement exchange rather than cash refund.",
            "Vision model verifies 95% match to Nike Pegasus 40 with clear sole separation at heel seam.",
            "Original camera EXIF verified from customer smartphone taken immediately prior to submission."
        ],
        "contradicting_evidence": [],
        "missing_evidence": [],
        "ai_recommendation": "offer_exchange",
        "customer_safe_explanation": "Hi Rajesh, we apologize for the sole defect on your Nike shoes! We have dispatched a brand new replacement pair via express delivery. The delivery partner will hand over the fresh pair and collect the defective one simultaneously."
    }
    save_return_and_case(c3_ret, c3_case, [h3])

    conn.close()
    print("Successfully seeded Amazon/Flipkart Multi-Category Catalog & Return Scenarios!")

if __name__ == "__main__":
    generate_all_assets()
    seed_database()
