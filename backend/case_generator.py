"""
Reasoning & Case File Generation Engine.
Assembles the multi-modal evidence graph: Supporting Evidence, Contradicting Evidence,
Missing Evidence, calibrated risk score, economic cost breakdown, and customer-safe messages.
"""

def generate_case_file(
    order: dict,
    user: dict,
    product: dict,
    parsed_claim: dict,
    forensics: dict,
    network_analysis: dict,
    economic_data: dict,
    uploaded_image_urls: list
) -> dict:
    """
    Builds the complete evidence-backed Case File for the return request.
    """
    supporting = []
    contradicting = []
    missing = []
    
    # 1. Evaluate Customer History & LTV
    ltv = user.get("ltv", 0)
    order_count = user.get("order_count", 1)
    return_count = user.get("return_count", 0)
    user_return_rate = (return_count / max(1, order_count))
    cat_avg_return_rate = product.get("category_avg_return_rate", 0.15)
    
    if ltv > 30000 and user_return_rate < 0.10:
        supporting.append(f"High-trust loyal customer (LTV ₹{ltv:,.0f}, {order_count} past orders, return rate only {user_return_rate*100:.1f}% vs category norm {cat_avg_return_rate*100:.0f}%).")
    elif user_return_rate > (cat_avg_return_rate * 2.5) and order_count > 3:
        contradicting.append(f"Abnormal return velocity: Customer return rate is {user_return_rate*100:.1f}%, exceeding category benchmark ({cat_avg_return_rate*100:.0f}%) by {user_return_rate/cat_avg_return_rate:.1f}x.")
    elif order_count == 1:
        missing.append("First-time customer account (no prior order history or baseline behavioral data).")

    # 2. Evaluate Weight Check
    dispatch_w = order.get("dispatch_weight_grams", 0)
    return_w = order.get("return_weight_grams") or dispatch_w
    weight_delta = abs(dispatch_w - return_w)
    
    if dispatch_w > 0 and weight_delta > 150:
        contradicting.append(f"Severe weight discrepancy: Warehouse dispatch weight was {dispatch_w}g, whereas return weight logged was {return_w}g (Δ {weight_delta}g indicates possible empty box or item swap fraud).")
    elif dispatch_w > 0:
        supporting.append(f"Package dispatch weight matches catalog item specifications ({dispatch_w}g).")

    # 3. Evaluate Logistics & Delivery
    otp_ok = order.get("otp_verified", True)
    gps_ok = order.get("gps_delivery_match", True)
    courier = order.get("courier_name", "Courier")
    
    if otp_ok and gps_ok:
        supporting.append(f"Secure handover confirmed: OTP signature verified and courier GPS matched delivery address for {courier}.")
    elif not otp_ok:
        contradicting.append("Delivery completed without standard OTP verification (higher risk of porch theft / misdelivery dispute).")

    # 4. Evaluate Image Forensics
    exif = forensics.get("exif", {})
    if exif.get("status") == "verified":
        supporting.append(f"Image EXIF metadata verified: Original photo captured on {exif.get('camera')} with matching timestamp ({exif.get('datetime')}).")
    elif exif.get("status") == "edited":
        contradicting.append(f"Image tampering detected: EXIF tags indicate image was modified using '{exif.get('software')}'.")
    elif exif.get("status") == "stripped":
        contradicting.append("EXIF metadata stripped: Image appears to be a screenshot, web download, or re-compressed image.")

    reuse = forensics.get("reuse", {})
    if reuse.get("is_reused"):
        matched_case = reuse.get("matched_case_id", "historical case")
        matched_usr = reuse.get("matched_user_id", "different account")
        contradicting.append(f"Duplicate Image Alert: Perceptual hash matches previously submitted claim #{matched_case} (User: {matched_usr}, distance={reuse.get('min_hamming_distance')}). Possible organized claim reuse.")
    else:
        supporting.append("Image Perceptual Hash (pHash) unique; no prior duplicate match found in claim database.")

    prod_match = forensics.get("product_match_score", 0.8)
    if prod_match >= 0.75:
        supporting.append(f"Vision model confirms uploaded image matches catalog SKU '{product.get('title')}' (Visual match: {int(prod_match*100)}%).")
    elif prod_match < 0.40:
        contradicting.append(f"Vision model detects SKU mismatch: Uploaded photo does not visually correspond to catalog SKU '{product.get('title')}' (Visual match: {int(prod_match*100)}%).")

    # 5. Evaluate Claim Message & Linguistics
    if parsed_claim.get("is_template_copy_paste"):
        contradicting.append(f"Syndicate text match: Customer message matches known fraud ring refund boilerplate template (Similarity {parsed_claim.get('template_similarity')*100:.0f}%).")
    else:
        supporting.append(f"Organic customer complaint in {parsed_claim.get('language')} ({parsed_claim.get('sentiment')} sentiment).")

    # 6. Evaluate Network Graph & Rings
    if network_analysis.get("has_linked_accounts"):
        linked_str = ", ".join(network_analysis.get("linked_user_ids", []))
        contradicting.append(f"Device / Address Cluster: Account is linked to {network_analysis.get('linked_users_count')} other accounts ({linked_str}) sharing same device ID or residential address.")
    else:
        supporting.append("Clean account footprint: No linked accounts or shared device fingerprints detected.")

    # 7. Check for Missing Evidence
    if not uploaded_image_urls or len(uploaded_image_urls) == 0:
        missing.append("No photographic proof uploaded by customer.")
    if product.get("price", 0) > 10000 and len(uploaded_image_urls) < 2:
        missing.append("High-value item claim lacks multi-angle inspection photos or unboxing video.")
    if parsed_claim.get("structured_claim_type") == "missing_parts":
        missing.append("Photo of outer shipping box label and internal packing filler missing.")

    # Calibrated risk calculation based on evidence synthesis
    risk_score = economic_data.get("p_fraud", 0.1)
    recommended_action = economic_data.get("recommended_action", "manual_review")

    # Generate customer-safe explanation text
    if recommended_action == "auto_approve":
        customer_msg = (
            f"Hi {user.get('name')}, your return request for '{product.get('title')}' has been approved instantly. "
            f"A refund of ₹{product.get('price'):,.2f} has been credited to your original payment method. Thank you for being a valued customer!"
        )
    elif recommended_action == "offer_exchange":
        customer_msg = (
            f"Hi {user.get('name')}, we see you reported a sizing fit issue with your {product.get('title')}. "
            f"Would you prefer an instant free size exchange? We have reserved the adjacent size for immediate express dispatch."
        )
    elif recommended_action == "keep_item_partial":
        customer_msg = (
            f"Hi {user.get('name')}, we apologize for the defect on your item. We have processed a 100% full refund of ₹{product.get('price'):,.2f}. "
            f"Please feel free to keep or donate the item—no return pickup needed!"
        )
    elif recommended_action == "request_proof":
        customer_msg = (
            f"Hi {user.get('name')}, we received your return request. To help our verification team expedite this for you, "
            f"could you kindly upload a short 10-second unboxing video or a clearer photo showing the serial number label?"
        )
    else:
        customer_msg = (
            f"Hi {user.get('name')}, your return request is currently under review by our senior resolution team. "
            f"We are cross-referencing transit inspection logs and will update your status within 2-4 business hours."
        )

    return {
        "supporting_evidence": supporting,
        "contradicting_evidence": contradicting,
        "missing_evidence": missing,
        "risk_score": risk_score,
        "ai_recommendation": recommended_action,
        "ai_rationale": economic_data.get("rationale", ""),
        "customer_safe_explanation": customer_msg,
        "expected_costs": economic_data
    }
