"""
SQLite Database Layer & Models for AI Return & Refund Intelligence Engine.
Persists users, products, orders, return requests, case files, historical image hashes,
and human-in-the-loop audit feedback logs for model retraining.
"""

import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "revera_refund.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    # 1. Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        phone TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'customer',
        ltv REAL NOT NULL DEFAULT 0.0,
        return_count INTEGER NOT NULL DEFAULT 0,
        order_count INTEGER NOT NULL DEFAULT 1,
        device_fingerprint TEXT,
        address TEXT,
        pincode TEXT,
        created_at TEXT NOT NULL
    );
    """)

    # 2. Products table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id TEXT PRIMARY KEY,
        sku TEXT NOT NULL,
        title TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL,
        variant TEXT,
        weight_grams INTEGER NOT NULL,
        catalog_image_url TEXT NOT NULL,
        category_avg_return_rate REAL NOT NULL DEFAULT 0.12
    );
    """)

    # 3. Orders table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        product_id TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Delivered',
        ordered_at TEXT NOT NULL,
        delivered_at TEXT NOT NULL,
        delivery_photo_url TEXT,
        dispatch_weight_grams INTEGER NOT NULL,
        return_weight_grams INTEGER,
        courier_name TEXT NOT NULL,
        pincode TEXT NOT NULL,
        otp_verified INTEGER NOT NULL DEFAULT 1,
        gps_delivery_match INTEGER NOT NULL DEFAULT 1,
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (product_id) REFERENCES products(id)
    );
    """)

    # 4. Return Requests table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS return_requests (
        id TEXT PRIMARY KEY,
        order_id TEXT NOT NULL,
        user_id TEXT NOT NULL,
        reason_category TEXT NOT NULL,
        customer_message TEXT,
        uploaded_image_urls TEXT NOT NULL, -- JSON array
        preferred_resolution TEXT NOT NULL DEFAULT 'refund',
        status TEXT NOT NULL DEFAULT 'pending',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (order_id) REFERENCES orders(id),
        FOREIGN KEY (user_id) REFERENCES users(id)
    );
    """)

    # 5. Case Files table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS case_files (
        id TEXT PRIMARY KEY,
        return_request_id TEXT NOT NULL UNIQUE,
        parsed_claim_json TEXT NOT NULL,
        forensics_json TEXT NOT NULL,
        risk_score REAL NOT NULL,
        expected_cost_json TEXT NOT NULL,
        supporting_evidence TEXT NOT NULL, -- JSON array
        contradicting_evidence TEXT NOT NULL, -- JSON array
        missing_evidence TEXT NOT NULL, -- JSON array
        ai_recommendation TEXT NOT NULL,
        customer_safe_explanation TEXT NOT NULL,
        admin_decision TEXT,
        admin_notes TEXT,
        decided_at TEXT,
        FOREIGN KEY (return_request_id) REFERENCES return_requests(id)
    );
    """)

    # 6. Historical Image Hashes (for duplicate/reuse detection)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS image_hashes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        hash TEXT NOT NULL,
        case_id TEXT,
        user_id TEXT,
        created_at TEXT NOT NULL
    );
    """)

    # 7. Audit & Training Feedback Log
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS feedback_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        return_request_id TEXT NOT NULL,
        ai_recommendation TEXT NOT NULL,
        ai_risk_score REAL NOT NULL,
        admin_action TEXT NOT NULL,
        admin_notes TEXT,
        agreement INTEGER NOT NULL, -- 1 if human agreed with AI, 0 if overridden
        timestamp TEXT NOT NULL
    );
    """)

    conn.commit()
    conn.close()

def save_return_and_case(
    return_req: dict,
    case_file: dict,
    image_hashes: list = None
):
    """Saves return request and associated case file atomically."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("""
    INSERT OR REPLACE INTO return_requests 
    (id, order_id, user_id, reason_category, customer_message, uploaded_image_urls, preferred_resolution, status, created_at, updated_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        return_req["id"],
        return_req["order_id"],
        return_req["user_id"],
        return_req["reason_category"],
        return_req["customer_message"],
        json.dumps(return_req["uploaded_image_urls"]),
        return_req.get("preferred_resolution", "refund"),
        return_req["status"],
        return_req["created_at"],
        return_req["updated_at"]
    ))

    cursor.execute("""
    INSERT OR REPLACE INTO case_files
    (id, return_request_id, parsed_claim_json, forensics_json, risk_score, expected_cost_json, 
     supporting_evidence, contradicting_evidence, missing_evidence, ai_recommendation, 
     customer_safe_explanation, admin_decision, admin_notes, decided_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        f"CASE-{return_req['id']}",
        return_req["id"],
        json.dumps(case_file.get("parsed_claim_json", {})),
        json.dumps(case_file.get("forensics_json", {})),
        case_file["risk_score"],
        json.dumps(case_file.get("expected_cost_json", {})),
        json.dumps(case_file.get("supporting_evidence", [])),
        json.dumps(case_file.get("contradicting_evidence", [])),
        json.dumps(case_file.get("missing_evidence", [])),
        case_file["ai_recommendation"],
        case_file.get("customer_safe_explanation", ""),
        case_file.get("admin_decision"),
        case_file.get("admin_notes"),
        case_file.get("decided_at")
    ))

    # Update order status
    order_status = "Return Requested"
    if return_req["status"] == "auto_approved":
        order_status = "Refunded (Auto)"
    cursor.execute("UPDATE orders SET status = ? WHERE id = ?", (order_status, return_req["order_id"]))

    # Save image hashes to history
    if image_hashes:
        now_str = datetime.now().isoformat()
        for h in image_hashes:
            cursor.execute("""
            INSERT INTO image_hashes (hash, case_id, user_id, created_at)
            VALUES (?, ?, ?, ?)
            """, (h, return_req["id"], return_req["user_id"], now_str))

    conn.commit()
    conn.close()

def get_return_by_id(return_id: str):
    """Fetches return request and full case file join with user, order, and product."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT 
        r.*,
        c.parsed_claim_json, c.forensics_json, c.risk_score, c.expected_cost_json,
        c.supporting_evidence, c.contradicting_evidence, c.missing_evidence,
        c.ai_recommendation, c.customer_safe_explanation, c.admin_decision, c.admin_notes, c.decided_at,
        u.name as user_name, u.email as user_email, u.phone as user_phone, u.ltv as user_ltv, 
        u.order_count as user_order_count, u.return_count as user_return_count, u.device_fingerprint,
        u.address as user_address, u.pincode as user_pincode,
        o.ordered_at, o.delivered_at, o.delivery_photo_url, o.dispatch_weight_grams, o.return_weight_grams,
        o.courier_name, o.pincode as order_pincode, o.otp_verified, o.gps_delivery_match,
        p.id as product_id, p.sku, p.title as product_title, p.category as product_category, 
        p.price as product_price, p.variant as product_variant, p.weight_grams as product_weight, 
        p.catalog_image_url, p.category_avg_return_rate
    FROM return_requests r
    LEFT JOIN case_files c ON r.id = c.return_request_id
    LEFT JOIN users u ON r.user_id = u.id
    LEFT JOIN orders o ON r.order_id = o.id
    LEFT JOIN products p ON o.product_id = p.id
    WHERE r.id = ?
    """, (return_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    
    d = dict(row)
    # Parse JSON fields
    d["uploaded_image_urls"] = json.loads(d["uploaded_image_urls"]) if d.get("uploaded_image_urls") else []
    d["parsed_claim_json"] = json.loads(d["parsed_claim_json"]) if d.get("parsed_claim_json") else {}
    d["forensics_json"] = json.loads(d["forensics_json"]) if d.get("forensics_json") else {}
    d["expected_cost_json"] = json.loads(d["expected_cost_json"]) if d.get("expected_cost_json") else {}
    d["supporting_evidence"] = json.loads(d["supporting_evidence"]) if d.get("supporting_evidence") else []
    d["contradicting_evidence"] = json.loads(d["contradicting_evidence"]) if d.get("contradicting_evidence") else []
    d["missing_evidence"] = json.loads(d["missing_evidence"]) if d.get("missing_evidence") else []
    return d

def get_all_returns(filter_type: str = "all"):
    """Fetches return requests for admin triage queue."""
    conn = get_db()
    cursor = conn.cursor()
    query = """
    SELECT 
        r.id as case_id, r.order_id, r.user_id, r.reason_category, r.status, r.created_at,
        c.risk_score, c.ai_recommendation, c.admin_decision,
        u.name as customer_name, u.ltv as customer_ltv,
        p.title as product_title, p.price as order_value, p.catalog_image_url
    FROM return_requests r
    LEFT JOIN case_files c ON r.id = c.return_request_id
    LEFT JOIN users u ON r.user_id = u.id
    LEFT JOIN orders o ON r.order_id = o.id
    LEFT JOIN products p ON o.product_id = p.id
    """
    params = []
    if filter_type == "needs_review":
        query += " WHERE r.status = 'manual_review' "
    elif filter_type == "high_value":
        query += " WHERE p.price >= 15000 "
    elif filter_type == "auto_approved":
        query += " WHERE r.status = 'auto_approved' "
    elif filter_type == "resolved":
        query += " WHERE r.status IN ('approved', 'partial_approved', 'exchanged', 'rejected') "
        
    query += " ORDER BY r.created_at DESC"
    cursor.execute(query, params)
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

def update_admin_decision(return_id: str, decision: str, notes: str = "", customer_msg: str = ""):
    """Updates admin decision, adjusts return status, and logs active feedback."""
    conn = get_db()
    cursor = conn.cursor()
    now_str = datetime.now().isoformat()
    
    # Map decision to return status
    status_map = {
        "approve_full": "approved",
        "approve_partial": "partial_approved",
        "offer_exchange": "exchanged",
        "request_proof": "proof_requested",
        "reject": "rejected"
    }
    new_status = status_map.get(decision, "approved")
    
    # Fetch existing AI recommendation for feedback log
    cursor.execute("SELECT ai_recommendation, risk_score FROM case_files WHERE return_request_id = ?", (return_id,))
    cf = cursor.fetchone()
    ai_rec = cf["ai_recommendation"] if cf else "unknown"
    ai_risk = cf["risk_score"] if cf else 0.5
    
    # Check if admin agreed with AI recommendation
    agreed = 1 if (
        (decision == "approve_full" and ai_rec == "auto_approve") or
        (decision == "offer_exchange" and ai_rec == "offer_exchange") or
        (decision == "approve_partial" and ai_rec == "keep_item_partial") or
        (decision == "request_proof" and ai_rec == "request_proof")
    ) else 0

    cursor.execute("""
    UPDATE return_requests 
    SET status = ?, updated_at = ?
    WHERE id = ?
    """, (new_status, now_str, return_id))
    
    cursor.execute("""
    UPDATE case_files
    SET admin_decision = ?, admin_notes = ?, customer_safe_explanation = COALESCE(NULLIF(?, ''), customer_safe_explanation), decided_at = ?
    WHERE return_request_id = ?
    """, (decision, notes, customer_msg, now_str, return_id))

    # Log training feedback
    cursor.execute("""
    INSERT INTO feedback_logs (return_request_id, ai_recommendation, ai_risk_score, admin_action, admin_notes, agreement, timestamp)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (return_id, ai_rec, ai_risk, decision, notes, agreed, now_str))

    # Update order status
    cursor.execute("SELECT order_id FROM return_requests WHERE id = ?", (return_id,))
    o_row = cursor.fetchone()
    if o_row:
        order_status_label = f"Return {new_status.replace('_', ' ').title()}"
        cursor.execute("UPDATE orders SET status = ? WHERE id = ?", (order_status_label, o_row["order_id"]))

    conn.commit()
    conn.close()

def get_historical_hashes():
    """Gets list of known image hashes."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT hash, case_id, user_id FROM image_hashes")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

def get_analytics():
    """Calculates merchant analytics: top returned SKUs, courier damage rates, abuse pincodes."""
    conn = get_db()
    cursor = conn.cursor()
    
    # 1. Top returned SKUs
    cursor.execute("""
    SELECT 
        p.sku, p.title, p.category, COUNT(r.id) as return_count,
        SUM(CASE WHEN r.reason_category = 'wrong_size' THEN 1 ELSE 0 END) as size_issues,
        SUM(CASE WHEN r.reason_category = 'damaged' THEN 1 ELSE 0 END) as damage_issues,
        SUM(CASE WHEN r.reason_category = 'not_as_described' THEN 1 ELSE 0 END) as quality_issues
    FROM return_requests r
    JOIN orders o ON r.order_id = o.id
    JOIN products p ON o.product_id = p.id
    GROUP BY p.sku, p.title, p.category
    ORDER BY return_count DESC
    LIMIT 6
    """)
    top_skus = [dict(r) for r in cursor.fetchall()]

    # 2. Courier damage performance
    cursor.execute("""
    SELECT 
        o.courier_name,
        COUNT(o.id) as total_shipments,
        SUM(CASE WHEN r.reason_category = 'damaged' THEN 1 ELSE 0 END) as damaged_count,
        ROUND((CAST(SUM(CASE WHEN r.reason_category = 'damaged' THEN 1 ELSE 0 END) as REAL) / MAX(1, COUNT(o.id))) * 100, 1) as damage_rate_pct
    FROM orders o
    LEFT JOIN return_requests r ON o.id = r.order_id
    GROUP BY o.courier_name
    ORDER BY damaged_count DESC
    """)
    courier_stats = [dict(r) for r in cursor.fetchall()]

    # 3. High-abuse pincodes
    cursor.execute("""
    SELECT 
        o.pincode,
        COUNT(r.id) as total_claims,
        SUM(CASE WHEN c.risk_score >= 0.6 THEN 1 ELSE 0 END) as flagged_fraud_count,
        ROUND(AVG(c.risk_score) * 100, 1) as avg_risk_pct
    FROM orders o
    JOIN return_requests r ON o.id = r.order_id
    JOIN case_files c ON r.id = c.return_request_id
    GROUP BY o.pincode
    ORDER BY flagged_fraud_count DESC, total_claims DESC
    LIMIT 5
    """)
    pincode_stats = [dict(r) for r in cursor.fetchall()]

    # 4. Global KPIs
    cursor.execute("SELECT COUNT(*) as total FROM return_requests")
    total_returns = cursor.fetchone()["total"]
    cursor.execute("SELECT COUNT(*) as auto_count FROM return_requests WHERE status = 'auto_approved'")
    auto_approved = cursor.fetchone()["auto_count"]
    cursor.execute("SELECT COUNT(*) as manual_count FROM return_requests WHERE status = 'manual_review'")
    manual_pending = cursor.fetchone()["manual_count"]
    cursor.execute("SELECT AVG(agreement) as acc FROM feedback_logs")
    acc_row = cursor.fetchone()
    ai_agreement = round((acc_row["acc"] or 0.88) * 100, 1)

    conn.close()
    return {
        "kpis": {
            "total_returns": total_returns,
            "auto_approval_rate_pct": round((auto_approved / max(1, total_returns)) * 100, 1),
            "manual_review_pending": manual_pending,
            "ai_human_agreement_pct": ai_agreement,
            "estimated_savings_inr": total_returns * 840
        },
        "top_returned_skus": top_skus,
        "courier_damage_rates": courier_stats,
        "high_abuse_pincodes": pincode_stats
    }
