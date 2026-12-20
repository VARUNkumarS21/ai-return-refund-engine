"""
Revera AI Return & Refund Intelligence Engine - Main Application Server.
Exposes REST endpoints for Customer Portal, Admin Investigator Console,
Merchant Analytics, and executes the real-time AI Evidence Pipeline.
"""

import os
import uuid
import json
import random
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory, render_template

from backend.database import (
    get_db, get_return_by_id, get_all_returns, update_admin_decision,
    get_historical_hashes, get_analytics, save_return_and_case
)
from backend.image_forensics import (
    analyze_uploaded_image, compute_phash, compute_dhash
)
from backend.claim_parser import parse_claim
from backend.network_graph import network_graph
from backend.economic_optimizer import calculate_expected_costs
from backend.case_generator import generate_case_file
from backend.seed_data import seed_database

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
UPLOADS_DIR = os.path.join(STATIC_DIR, "uploads")

app = Flask(__name__, static_folder=STATIC_DIR, static_url_path="/static")

# Enable CORS for local development if needed
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

@app.route("/")
def index():
    return send_from_directory(STATIC_DIR, "index.html")

# -------------------------------------------------------------
# USER / CUSTOMER PORTAL ENDPOINTS
# -------------------------------------------------------------

@app.route("/api/users", methods=["GET"])
def list_users():
    """Lists customer personas for switching views in the demo."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, email, phone, role, ltv, return_count, order_count, pincode FROM users WHERE role='customer'")
    users = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return jsonify(users)

@app.route("/api/products", methods=["GET"])
def list_products():
    """Lists catalog products."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products ORDER BY price ASC")
    products = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return jsonify(products)

@app.route("/api/orders", methods=["GET", "POST"])
def orders_handler():
    """Fetches user orders or creates a new demo order."""
    conn = get_db()
    cursor = conn.cursor()
    
    if request.method == "POST":
        # Create a quick demo order
        data = request.json or {}
        user_id = data.get("user_id", "USR-101")
        product_id = data.get("product_id", "PRD-001")
        courier = data.get("courier_name", "BlueDart Express")
        
        cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        prod = cursor.fetchone()
        if not prod:
            conn.close()
            return jsonify({"error": "Product not found"}), 404
            
        cursor.execute("SELECT pincode FROM users WHERE id = ?", (user_id,))
        u = cursor.fetchone()
        pincode = u["pincode"] if u else "400076"
        
        order_id = f"ORD-{random.randint(7010, 9999)}"
        now_str = datetime.now().isoformat()
        dispatch_w = prod["weight_grams"] + 20
        
        # Use existing catalog image as basis for delivery proof
        delivery_photo = prod["catalog_image_url"]
        
        cursor.execute("""
        INSERT INTO orders (id, user_id, product_id, status, ordered_at, delivered_at, delivery_photo_url, dispatch_weight_grams, return_weight_grams, courier_name, pincode, otp_verified, gps_delivery_match)
        VALUES (?, ?, ?, 'Delivered', ?, ?, ?, ?, ?, ?, ?, 1, 1)
        """, (order_id, user_id, product_id, now_str, now_str, delivery_photo, dispatch_w, dispatch_w, courier, pincode))
        
        # Increment user order count
        cursor.execute("UPDATE users SET order_count = order_count + 1 WHERE id = ?", (user_id,))
        conn.commit()
        conn.close()
        return jsonify({"message": "Demo order created", "order_id": order_id})

    # GET orders
    user_id = request.args.get("user_id")
    query = """
    SELECT 
        o.*, p.title as product_title, p.sku as product_sku, p.category as product_category,
        p.price as product_price, p.variant as product_variant, p.catalog_image_url,
        r.id as return_id, r.status as return_status, r.reason_category as return_reason,
        c.risk_score, c.ai_recommendation, c.customer_safe_explanation
    FROM orders o
    JOIN products p ON o.product_id = p.id
    LEFT JOIN return_requests r ON o.id = r.order_id
    LEFT JOIN case_files c ON r.id = c.return_request_id
    """
    params = []
    if user_id:
        query += " WHERE o.user_id = ? "
        params.append(user_id)
        
    query += " ORDER BY o.ordered_at DESC"
    cursor.execute(query, params)
    orders = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return jsonify(orders)

@app.route("/api/returns", methods=["POST"])
def submit_return():
    """
    Core Return Submission Pipeline.
    Receives customer claim, executes multimodal AI Evidence Engine,
    computes Expected Cost math, and routes to auto-approve or manual review.
    """
    order_id = request.form.get("order_id")
    user_id = request.form.get("user_id")
    reason_category = request.form.get("reason_category", "damaged")
    customer_message = request.form.get("customer_message", "")
    preferred_resolution = request.form.get("preferred_resolution", "refund")
    
    if not order_id or not user_id:
        return jsonify({"error": "order_id and user_id required"}), 400

    conn = get_db()
    cursor = conn.cursor()
    
    # Check if return already exists for this order
    cursor.execute("SELECT id FROM return_requests WHERE order_id = ?", (order_id,))
    existing = cursor.fetchone()
    if existing:
        conn.close()
        return jsonify({"error": "Return already exists for this order", "return_id": existing["id"]}), 400

    # Fetch order, product, user
    cursor.execute("""
    SELECT o.*, p.id as product_id, p.title, p.sku, p.price, p.category, p.variant, p.weight_grams, 
           p.catalog_image_url, p.category_avg_return_rate,
           u.name as user_name, u.email as user_email, u.phone as user_phone, u.ltv as user_ltv, 
           u.order_count as user_order_count, u.return_count as user_return_count, u.device_fingerprint,
           u.address as user_address, u.pincode as user_pincode
    FROM orders o
    JOIN products p ON o.product_id = p.id
    JOIN users u ON o.user_id = u.id
    WHERE o.id = ? AND o.user_id = ?
    """, (order_id, user_id))
    order_row = cursor.fetchone()
    conn.close()
    
    if not order_row:
        return jsonify({"error": "Order not found"}), 404
        
    order_info = dict(order_row)
    
    # 1. Process uploaded files
    uploaded_urls = []
    saved_filepaths = []
    image_hashes = []
    
    files = request.files.getlist("images")
    if files:
        for f in files:
            if f.filename:
                ext = os.path.splitext(f.filename)[1] or ".jpg"
                filename = f"upload_{uuid.uuid4().hex[:8]}{ext}"
                filepath = os.path.join(UPLOADS_DIR, filename)
                f.save(filepath)
                uploaded_urls.append(f"/static/uploads/{filename}")
                saved_filepaths.append(filepath)
                
                # Compute hash
                ph = compute_phash(filepath)
                image_hashes.append(ph)

    # If user selected an existing demo image url or didn't upload
    sample_img = request.form.get("sample_image_url") or request.form.get("image_url")
    if not uploaded_urls and sample_img:
        uploaded_urls.append(sample_img)
        rel_path = sample_img.lstrip("/").replace("/", os.sep)
        full_p = os.path.join(BASE_DIR, rel_path)
        if os.path.exists(full_p):
            saved_filepaths.append(full_p)
            image_hashes.append(compute_phash(full_p))

    # Fallback placeholder image if none provided
    if not uploaded_urls:
        uploaded_urls = [order_info["catalog_image_url"]]
        rel_path = order_info["catalog_image_url"].lstrip("/").replace("/", os.sep)
        saved_filepaths.append(os.path.join(BASE_DIR, rel_path))

    # 2. RUN AI PIPELINE MODULES
    # A. Claim Parsing
    parsed_claim = parse_claim(customer_message, reason_category)
    
    # B. Image Forensics
    historical_hashes = get_historical_hashes()
    primary_image_path = saved_filepaths[0] if saved_filepaths else None
    
    catalog_full_path = os.path.join(BASE_DIR, order_info["catalog_image_url"].lstrip("/").replace("/", os.sep))
    delivery_full_path = os.path.join(BASE_DIR, order_info["delivery_photo_url"].lstrip("/").replace("/", os.sep))
    
    forensics = analyze_uploaded_image(
        primary_image_path,
        catalog_path=catalog_full_path,
        delivery_path=delivery_full_path,
        historical_hashes=historical_hashes
    )
    
    # C. Network & Ring Detection
    network_analysis = network_graph.analyze_user_network(user_id)
    
    # D. Calibrate Risk Probability P(fraud)
    p_fraud = 0.05
    if forensics["exif"]["is_tampered"]:
        p_fraud += 0.45
    if forensics["exif"]["is_stripped"]:
        p_fraud += 0.20
    if forensics["reuse"]["is_reused"]:
        p_fraud += 0.50
    if parsed_claim["is_template_copy_paste"]:
        p_fraud += 0.35
    if network_analysis["is_ring_suspect"]:
        p_fraud += 0.25
        
    # Weight delta penalty
    dispatch_w = order_info.get("dispatch_weight_grams", 0)
    return_w = order_info.get("return_weight_grams") or dispatch_w
    if abs(dispatch_w - return_w) > 150:
        p_fraud += 0.40
        
    # Loyal customer trust credit
    if order_info["user_ltv"] > 40000 and (order_info["user_return_count"] / max(1, order_info["user_order_count"])) < 0.10:
        p_fraud = max(0.04, p_fraud - 0.20)
        
    p_fraud = round(min(0.98, max(0.03, p_fraud)), 3)
    
    # E. Economic Cost Optimization
    economic_data = calculate_expected_costs(
        refund_value=order_info["price"],
        p_fraud=p_fraud,
        customer_ltv=order_info["user_ltv"],
        weight_grams=order_info["weight_grams"],
        claim_type=parsed_claim["structured_claim_type"],
        category=order_info["category"]
    )
    
    # F. Assemble Case File
    case_file_data = generate_case_file(
        order=order_info,
        user=order_info,
        product=order_info,
        parsed_claim=parsed_claim,
        forensics=forensics,
        network_analysis=network_analysis,
        economic_data=economic_data,
        uploaded_image_urls=uploaded_urls
    )
    
    # Routing decision:
    # Auto-approve only if recommendation is auto_approve AND p_fraud is low AND no red forensics
    is_auto_approved = (
        economic_data["recommended_action"] in ["auto_approve", "keep_item_partial"] 
        and p_fraud < 0.20 
        and not forensics["exif"]["is_tampered"] 
        and not forensics["reuse"]["is_reused"]
    )
    final_status = "auto_approved" if is_auto_approved else "manual_review"

    return_id = f"RET-{random.randint(4000, 9999)}"
    now_str = datetime.now().isoformat()
    
    return_req = {
        "id": return_id,
        "order_id": order_id,
        "user_id": user_id,
        "reason_category": reason_category,
        "customer_message": customer_message,
        "uploaded_image_urls": uploaded_urls,
        "preferred_resolution": preferred_resolution,
        "status": final_status,
        "created_at": now_str,
        "updated_at": now_str
    }
    
    case_file_record = {
        "parsed_claim_json": parsed_claim,
        "forensics_json": forensics,
        "risk_score": p_fraud,
        "expected_cost_json": economic_data,
        "supporting_evidence": case_file_data["supporting_evidence"],
        "contradicting_evidence": case_file_data["contradicting_evidence"],
        "missing_evidence": case_file_data["missing_evidence"],
        "ai_recommendation": case_file_data["ai_recommendation"],
        "customer_safe_explanation": case_file_data["customer_safe_explanation"]
    }
    
    save_return_and_case(return_req, case_file_record, image_hashes)
    
    # Fetch full created return record
    full_result = get_return_by_id(return_id)
    return jsonify(full_result), 201

@app.route("/api/returns/<return_id>", methods=["GET"])
def get_single_return(return_id):
    """Fetches full details and live status for a return request."""
    ret = get_return_by_id(return_id)
    if not ret:
        return jsonify({"error": "Return not found"}), 404
    return jsonify(ret)

# -------------------------------------------------------------
# ADMIN DASHBOARD & INVESTIGATOR CONSOLE ENDPOINTS
# -------------------------------------------------------------

@app.route("/api/admin/returns", methods=["GET"])
def admin_returns_queue():
    """Triage queue list with search and filter support."""
    filter_type = request.args.get("filter", "all")
    returns = get_all_returns(filter_type)
    return jsonify(returns)

@app.route("/api/admin/returns/<return_id>", methods=["GET"])
def admin_case_detail(return_id):
    """Complete Case File Detail View for the investigator console."""
    case = get_return_by_id(return_id)
    if not case:
        return jsonify({"error": "Case not found"}), 404
        
    # Include network graph insights for investigator
    net_data = network_graph.analyze_user_network(case["user_id"])
    case["network_graph"] = net_data
    return jsonify(case)

@app.route("/api/admin/returns/<return_id>/decision", methods=["POST"])
def admin_take_decision(return_id):
    """
    1-Click Action Bar endpoint.
    Admin resolves the case (Approve Full, Approve Partial, Offer Exchange, Request Proof, Reject).
    Updates customer status in real-time and logs decision into feedback log for retraining.
    """
    data = request.json or {}
    decision = data.get("decision", "approve_full")
    notes = data.get("notes", "")
    customer_msg = data.get("customer_safe_explanation", "")
    
    update_admin_decision(return_id, decision, notes, customer_msg)
    
    updated_case = get_return_by_id(return_id)
    return jsonify({
        "message": "Decision recorded and customer status updated successfully",
        "case": updated_case
    })

# -------------------------------------------------------------
# MERCHANT ANALYTICS & DEMO UTILITIES
# -------------------------------------------------------------

@app.route("/api/analytics", methods=["GET"])
def merchant_analytics():
    """Merchant-facing analytics: top returned SKUs, courier damage rate, abuse hotspots."""
    return jsonify(get_analytics())

@app.route("/api/reset_demo", methods=["POST"])
def reset_demo():
    """Resets the database back to clean seed data state."""
    seed_database()
    return jsonify({"message": "Demo database successfully reset with fresh test scenarios"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
