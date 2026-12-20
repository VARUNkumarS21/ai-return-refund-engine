"""
Economic Decision Layer & Cost Optimizer.
Calculates expected financial cost of each potential resolution action:
Cost(Approve) = RefundValue * P(fraud) + ReverseShippingCost
Cost(Investigate) = ReviewCost + ChurnRisk * (1 - P(fraud))
Picks the cheapest correct business action, balancing fraud prevention with customer LTV.
"""

def calculate_expected_costs(
    refund_value: float,
    p_fraud: float,
    customer_ltv: float,
    weight_grams: int = 500,
    claim_type: str = "damaged",
    category: str = "Electronics"
) -> dict:
    """
    Computes mathematical expected costs across all resolution paths.
    """
    # 1. Reverse shipping cost based on package weight
    # Base reverse logistics: ₹80 up to 500g, +₹35 per additional 500g
    weight_units = max(1, (weight_grams + 499) // 500)
    reverse_shipping_cost = 80.0 + (weight_units - 1) * 35.0
    
    # High value electronics require insured return shipping
    if refund_value > 15000:
        reverse_shipping_cost += 150.0  # Insurance + special handling
        
    # 2. Human review cost (analyst time + SLA management)
    review_cost = 140.0
    
    # 3. Customer Churn Risk calculation
    # If customer is honest (1 - P(fraud)), hassle of investigation risks churn
    # Honest loyal customers (high LTV) have higher churn risk impact
    base_churn_prob = 0.08  # 8% baseline chance honest customer ceases ordering
    churn_cost = customer_ltv * base_churn_prob
    
    # 4. Core Cost Formulas from Blueprint
    p_honest = max(0.0, 1.0 - p_fraud)
    cost_approve = (refund_value * p_fraud) + reverse_shipping_cost
    cost_investigate = review_cost + (churn_cost * p_honest)
    
    # 5. Specialized cost alternatives:
    # Keep Item (Drop-ship write-off):
    # Customer keeps item, gets refund, saving reverse shipping
    cost_keep_item = (refund_value * p_fraud)  # No reverse shipping!
    
    # Exchange option (for sizing / fit issues in fashion/footwear):
    # Retains customer revenue, cost is standard reverse + replacement delivery (~₹150)
    cost_exchange = 150.0 + (refund_value * 0.15 * p_fraud)
    
    # 6. Action Recommendation Logic:
    recommendation = "manual_review"
    rationale = ""
    
    # Case A: Low value item where return shipping exceeds or nears item value
    if refund_value < (reverse_shipping_cost * 2.2) and p_fraud < 0.35:
        recommendation = "keep_item_partial"
        rationale = (
            f"Expected Cost to approve (₹{cost_approve:.0f}) includes ₹{reverse_shipping_cost:.0f} reverse shipping. "
            f"Auto-refunding while letting customer keep item costs only ₹{cost_keep_item:.0f}."
        )
    # Case B: Clear honest claim where approving is mathematically cheaper than investigating
    elif p_fraud < 0.25 and cost_approve < cost_investigate:
        recommendation = "auto_approve"
        rationale = (
            f"Cost(Approve) = ₹{cost_approve:.0f} vs Cost(Investigate) = ₹{cost_investigate:.0f}. "
            f"Auto-approval protects ₹{customer_ltv:,.0f} LTV customer from churn friction."
        )
    # Case C: Sizing / fit issue on footwear/apparel
    elif claim_type in ["wrong_size", "fit_issue"] and category in ["Fashion", "Footwear", "Apparel"]:
        recommendation = "offer_exchange"
        rationale = (
            f"Fit issue in {category}. Customer LTV is ₹{customer_ltv:,.0f}. "
            f"Exchange preserves gross merchandise value and prevents return churning."
        )
    # Case D: Ambiguous claim on valuable customer
    elif p_fraud >= 0.25 and p_fraud <= 0.65 and customer_ltv > 25000:
        recommendation = "request_proof"
        rationale = (
            f"P(Fraud) is ambiguous ({int(p_fraud*100)}%). Due to high customer LTV (₹{customer_ltv:,.0f}), "
            f"requesting an unboxing video/clearer tag photo is safer than flat rejection."
        )
    # Case E: High fraud probability
    elif p_fraud > 0.70:
        recommendation = "manual_review"
        rationale = (
            f"High fraud risk ({int(p_fraud*100)}%). Expected fraud loss is ₹{refund_value * p_fraud:,.0f}. "
            f"Manual investigation is cost-effective (₹{cost_investigate:.0f} vs ₹{cost_approve:.0f})."
        )
    else:
        recommendation = "manual_review"
        rationale = (
            f"Cost(Investigate) ₹{cost_investigate:.0f} vs Cost(Approve) ₹{cost_approve:.0f}. "
            f"Route to triage queue for human verification."
        )

    return {
        "refund_value": round(refund_value, 2),
        "p_fraud": round(p_fraud, 3),
        "p_honest": round(p_honest, 3),
        "reverse_shipping_cost": round(reverse_shipping_cost, 2),
        "review_cost": round(review_cost, 2),
        "churn_cost_risk": round(churn_cost * p_honest, 2),
        "cost_approve": round(cost_approve, 2),
        "cost_investigate": round(cost_investigate, 2),
        "cost_keep_item": round(cost_keep_item, 2),
        "cost_exchange": round(cost_exchange, 2),
        "cheapest_action": min(
            [("approve", cost_approve), ("investigate", cost_investigate), ("keep_item", cost_keep_item)],
            key=lambda x: x[1]
        )[0],
        "recommended_action": recommendation,
        "rationale": rationale
    }
