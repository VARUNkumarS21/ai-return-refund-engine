"""
Presentation Builder for REVERA AI: An Evidence-Based Cognitive Return & Refund Intelligence Engine.
Uses the exact Dayananda Sagar University (DSU) presentation template:
media_1795243912680_33b45e86.pptx
Adheres strictly to user instructions:
- Keep it minimal, don't use too much content.
- Use flowchart, output diagrams where necessary.
- Outputs clean presentation in PPTX format.
"""

import os
import pptx
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_PATH = r"C:\Users\Varun Kumar\.gemini\antigravity\brain\a2c05dc9-25c2-4eeb-8cf8-f11fffa9da60\.user_uploaded\media_1795243912680_33b45e86.pptx"
ASSETS_DIR = os.path.join(BASE_DIR, "report_assets")
OUTPUT_PPTX_WORKSPACE = os.path.join(BASE_DIR, "REVERA_AI_Presentation.pptx")
OUTPUT_PPTX_DOWNLOADS = os.path.join(r"C:\Users\Varun Kumar\Downloads", "REVERA_AI_Presentation.pptx")

# Palette
COLOR_TEAL = RGBColor(43, 103, 119)    # #2b6777
COLOR_SAGE = RGBColor(82, 171, 152)    # #52ab98
COLOR_DARK = RGBColor(24, 55, 64)      # #183740
COLOR_GRAY = RGBColor(86, 114, 125)    # #56727d
COLOR_WHITE = RGBColor(255, 255, 255)

def remove_shape(shape):
    """Safely removes a shape from its parent slide XML."""
    sp = shape._element
    sp.getparent().remove(sp)

def format_paragraph(p, text, font_size=14, bold=False, color=COLOR_DARK, align=PP_ALIGN.LEFT, space_after=Pt(4), font_name="Segoe UI"):
    """Helper to populate and format text in a paragraph."""
    p.text = text
    p.alignment = align
    p.font.name = font_name
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.space_after = space_after

def build_presentation():
    print(f"Loading template: {TEMPLATE_PATH}")
    prs = Presentation(TEMPLATE_PATH)

    # -------------------------------------------------------------
    # SLIDE 1: Title Slide
    # -------------------------------------------------------------
    print("Building Slide 1: Title Slide...")
    slide1 = prs.slides[0]
    for s in slide1.shapes:
        if s.name == "Text 1" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            p = tf.paragraphs[0]
            format_paragraph(p, "REVERA AI", font_size=36, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 2" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            p = tf.paragraphs[0]
            format_paragraph(p, "Cognitive Return & Refund Intelligence Engine\nEvidence-Based Decisions for E-Commerce Platforms", font_size=17, bold=False, color=COLOR_DARK)
        elif s.name == "TextBox 4" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            p = tf.paragraphs[0]
            format_paragraph(p, "DEPARTMENT OF ARTIFICIAL INTELLIGENCE & ROBOTICS", font_size=11, bold=True, color=COLOR_GRAY)
        elif s.name == "TextBox 7" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            p0 = tf.paragraphs[0]
            format_paragraph(p0, "PRESENTED BY :", font_size=11, bold=True, color=COLOR_TEAL, space_after=Pt(2))
            members = [
                "VARUN KUMAR S (ENG23RA0022)",
                "BRIJESH KUMAR B T (ENG23RA0004)",
                "SIDDU (ENG23RA0018)"
            ]
            for m in members:
                pm = tf.add_paragraph()
                format_paragraph(pm, m, font_size=10.5, bold=True, color=COLOR_DARK, space_after=Pt(2))
        elif s.shape_type == pptx.enum.shapes.MSO_SHAPE_TYPE.PICTURE and s.width > 2500000:
            # Replace old robot image with new REVERA hero graphic
            left, top, width, height = s.left, s.top, s.width, s.height
            remove_shape(s)
            hero_path = os.path.join(ASSETS_DIR, "slide1_hero_graphic.png")
            if os.path.exists(hero_path):
                slide1.shapes.add_picture(hero_path, left, top, width, height)

    # -------------------------------------------------------------
    # SLIDE 2: Problem Statement & Motivation
    # -------------------------------------------------------------
    print("Building Slide 2: Problem Statement & Motivation...")
    slide2 = prs.slides[1]
    for s in slide2.shapes:
        if s.name == "Text 2" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Problem Statement & Motivation", font_size=22, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 6" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "The Return Fraud Crisis", font_size=16, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 7" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            points = [
                "• E-commerce return fraud costs Indian retail over ₹40,000 Cr annually.",
                "• Syndicates exploit returns via empty boxes, wardrobing, and edited images.",
                "• Genuine buyers face frustrating delays and wrongful claim rejections."
            ]
            for idx, pt in enumerate(points):
                p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                format_paragraph(p, pt, font_size=12, color=COLOR_DARK, space_after=Pt(3))
        elif s.name == "Text 10" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Why Cognitive AI?", font_size=16, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 11" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            points = [
                "• Blunt rule engines rely on rigid global thresholds (e.g., ban if returns > 30%).",
                "• Fashion return rate of 30% is normal, but 30% in electronics is highly anomalous.",
                "• Monolithic ML models output unexplainable risk scores without physical evidence."
            ]
            for idx, pt in enumerate(points):
                p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                format_paragraph(p, pt, font_size=12, color=COLOR_DARK, space_after=Pt(3))
        elif s.name == "Text 14" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Our Solution: REVERA AI", font_size=16, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 15" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            points = [
                "• Evidence-Based Cognitive Engine: Answers (1) What is claimed? (2) What does evidence prove? (3) What is the cheapest business action?",
                "• Auditable Case File with supporting, contradicting, and missing facts, paired with an Economic Decision Optimizer for minimum expected financial loss."
            ]
            for idx, pt in enumerate(points):
                p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                format_paragraph(p, pt, font_size=12, color=COLOR_DARK, space_after=Pt(3))

    # -------------------------------------------------------------
    # SLIDE 3: Objectives
    # -------------------------------------------------------------
    print("Building Slide 3: Objectives...")
    slide3 = prs.slides[2]
    for s in slide3.shapes:
        if s.name == "Text 2" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Objectives", font_size=22, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 4" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            objectives = [
                "1. Multimodal Claim Understanding: Parse customer text, sentiment, and regional Hinglish complaints while identifying fraud ring copy-paste templates.",
                "2. Digital Image Forensics: Inspect camera EXIF metadata and generate 64-bit DCT perceptual hashes (pHash) to detect photo tampering and cross-account reuse.",
                "3. Logistics & Physical Verification: Cross-validate courier delivery proof-of-delivery (POD) and warehouse dispatch vs. return parcel weight deltas.",
                "4. Identity & Ring Detection: Map user accounts, phone numbers, and delivery addresses via graph clustering to isolate organized fraud rings.",
                "5. Economic Decision Optimization: Compute expected financial cost across approval, review, and exchange paths to maximize merchant gross margin."
            ]
            for idx, obj in enumerate(objectives):
                p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                format_paragraph(p, obj, font_size=13.5, color=COLOR_DARK, space_after=Pt(10))

    # -------------------------------------------------------------
    # SLIDE 4: Core Engine & Multi-Sensor Verification
    # -------------------------------------------------------------
    print("Building Slide 4: Multi-Sensor Evidence Engine...")
    slide4 = prs.slides[3]
    for s in list(slide4.shapes):
        if s.name == "Text 2" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Multi-Sensor Evidence Engine", font_size=22, bold=True, color=COLOR_TEAL)
        elif s.shape_type == pptx.enum.shapes.MSO_SHAPE_TYPE.PICTURE and s.width > 2500000:
            left, top, width, height = s.left, s.top, s.width, s.height
            remove_shape(s)
            diag_path = os.path.join(ASSETS_DIR, "slide4_sensor_diagram.png")
            if os.path.exists(diag_path):
                slide4.shapes.add_picture(diag_path, left, top, width, height)
        elif s.name == "Text 6" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Claim Parser (NLP)", font_size=15, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 7" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Tokenizes claims, parses Hinglish/regional dialects, and computes Jaccard similarity against syndicate templates.", font_size=11.5, color=COLOR_DARK)
        elif s.name == "Text 10" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Image Forensics (Vision)", font_size=15, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 11" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Extracts camera EXIF tags, flags Photoshop/editing software, and computes 64-bit DCT perceptual hash.", font_size=11.5, color=COLOR_DARK)
        elif s.name == "Text 14" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Logistics & Weight Check", font_size=15, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 15" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Compares dispatch weight vs. return hub weight to catch empty-box and stone-substitution fraud.", font_size=11.5, color=COLOR_DARK)
        elif s.name == "Text 18" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Identity & Network Graph", font_size=15, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 19" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Evaluates category return velocity and clusters device/address links to uncover coordinated abuse rings.", font_size=11.5, color=COLOR_DARK)

    # -------------------------------------------------------------
    # SLIDE 5: Tools & Technologies
    # -------------------------------------------------------------
    print("Building Slide 5: Tools & Technologies...")
    slide5 = prs.slides[4]
    for s in slide5.shapes:
        if s.name == "Text 2" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Tools & Technologies", font_size=22, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 6" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Python & Flask Microservices", font_size=15, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 7" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "High-throughput WSGI REST API engine orchestrating ingestion, forensic analysis, and decision dispatch in under 480ms.", font_size=11.5, color=COLOR_DARK)
        elif s.name == "Text 10" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Perceptual Hashing (SciPy 2D-DCT)", font_size=15, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 11" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "64-bit Discrete Cosine Transform algorithm enabling sub-50ms Hamming distance lookup across historical return databases.", font_size=11.5, color=COLOR_DARK)
        elif s.name == "Text 14" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Digital Forensics (Piexif & PIL)", font_size=15, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 15" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Low-level EXIF header parsing, camera sensor validation, and metadata tampering analysis to catch edited images.", font_size=11.5, color=COLOR_DARK)
        elif s.name == "Text 18" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "SQLite3 & Dual-Tone Tailwind UI", font_size=15, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 19" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Relational persistence for case files, image hashes, and audit logs; responsive dual-tone user and investigator consoles.", font_size=11.5, color=COLOR_DARK)

    # -------------------------------------------------------------
    # SLIDE 6: System Architecture Flowchart
    # -------------------------------------------------------------
    print("Building Slide 6: System Architecture Flowchart...")
    slide6 = prs.slides[5]
    # Remove old boxes on slide 6 except header and DSU logo
    for s in list(slide6.shapes):
        if s.name == "Text 2" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "System Architecture (Cognitive Multi-Tier Pipeline)", font_size=22, bold=True, color=COLOR_TEAL)
        elif s.name not in ["Shape 0", "Shape 1", "Text 2", "Text 3"] and s.shape_type != pptx.enum.shapes.MSO_SHAPE_TYPE.PICTURE:
            remove_shape(s)

    # Add the high-resolution architecture diagram
    arch_path = os.path.join(ASSETS_DIR, "architecture_flowchart.png")
    if os.path.exists(arch_path):
        slide6.shapes.add_picture(arch_path, 457200, 1050000, 8229600, 3300000)

    # Caption box below architecture diagram
    tx_box = slide6.shapes.add_textbox(457200, 4420000, 8229600, 350000)
    tf = tx_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    format_paragraph(p, "Decoupled 4-Tier Cognitive Pipeline: Fact-finding specialized sensors converge into the central Evidence Graph, directing the Economic Decision Optimizer.", font_size=11.5, bold=True, color=COLOR_TEAL, align=PP_ALIGN.CENTER)

    # -------------------------------------------------------------
    # SLIDE 7: Workflow Chart (Native Shapes)
    # -------------------------------------------------------------
    print("Building Slide 7: End-to-End Decision Workflow...")
    slide7 = prs.slides[6]
    for s in slide7.shapes:
        if s.name == "Text 2" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "End-to-End Decision Workflow", font_size=22, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 5" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "START: Customer Claim Submitted\n(Reason, Text, Defect Image)", font_size=11, bold=True, color=COLOR_DARK, align=PP_ALIGN.CENTER)
        elif s.name == "Text 7" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Telemetry & Master Data Ingestion\n(Catalog, Carrier POD, Weight)", font_size=11, bold=True, color=COLOR_DARK, align=PP_ALIGN.CENTER)
        elif s.name == "Text 9" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Parallel Sensor Evidence Forensics\n(NLP, EXIF, 64-bit DCT pHash)", font_size=11, bold=True, color=COLOR_DARK, align=PP_ALIGN.CENTER)
        elif s.name == "Text 11" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Synthesize Evidence Graph\n(Supports, Contradicts, Gaps)", font_size=11, bold=True, color=COLOR_DARK, align=PP_ALIGN.CENTER)
        elif s.name == "Text 17" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "High Risk / Fraud Detected?", font_size=11.5, bold=True, color=RGBColor(217, 83, 79), align=PP_ALIGN.CENTER)
        elif s.name == "Text 19" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Flag Contradictions &\nTamper Badges (P > 80%)", font_size=11, bold=True, color=COLOR_DARK, align=PP_ALIGN.CENTER)
        elif s.name == "Text 21" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Route to Investigator\nTriage Queue", font_size=11, bold=True, color=COLOR_DARK, align=PP_ALIGN.CENTER)
        elif s.name == "Text 23" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Adjudicate via 3-Way\nCase File Console", font_size=11, bold=True, color=COLOR_DARK, align=PP_ALIGN.CENTER)
        elif s.name == "Text 27" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Yes", font_size=11, bold=True, color=RGBColor(217, 83, 79))
        elif s.name == "Text 28" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "No: Economic Optimization -> Auto-Approve Write-Off or Offer Exchange", font_size=11, bold=True, color=COLOR_SAGE)
        elif s.name == "Text 29" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Decisions optimize expected financial cost: Cost(Approve) vs Cost(Investigate) vs Cost(Exchange).", font_size=10.5, color=COLOR_DARK)
        elif s.name == "Text 40" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Human investigator decisions feed active learning retraining to continuously refine forensic thresholds.", font_size=10.5, color=COLOR_DARK)

    # -------------------------------------------------------------
    # SLIDE 8: Multi-Category Product Scenarios
    # -------------------------------------------------------------
    print("Building Slide 8: Multi-Category Product Scenarios...")
    slide8 = prs.slides[7]
    for s in list(slide8.shapes):
        if s.name == "Text 2" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Multi-Category Product Scenarios", font_size=22, bold=True, color=COLOR_TEAL)
        elif s.shape_type == pptx.enum.shapes.MSO_SHAPE_TYPE.PICTURE and s.width > 2500000:
            left, top, width, height = s.left, s.top, s.width, s.height
            remove_shape(s)
            scen_path = os.path.join(ASSETS_DIR, "slide8_product_scenarios.png")
            if os.path.exists(scen_path):
                slide8.shapes.add_picture(scen_path, left, top, width, height)
        elif s.name == "Text 5" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            points = [
                "• Electronics (Samsung 4K TV & S23): High GMV items requiring strict serial verification, panel crack inspection, and weight check.",
                "• Clothing & Footwear (Nike Pegasus 40): Size & fit issues routed to doorstep unit exchanges, preserving GMV and eliminating return shipping loss.",
                "• FMCG & Groceries (Dabur Honey 1kg): Low-cost shattered jar auto-approved for instant refund without return pickup, saving ₹115 reverse freight.",
                "• Syndicate Fraud Attacks: High-risk claims with reused images (pHash match) and Photoshop EXIF metadata locked for investigation.",
                "• Grounded Catalog Benchmarks: Every return is validated against original catalog masters and carrier proof-of-delivery (POD) records."
            ]
            for idx, pt in enumerate(points):
                p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                format_paragraph(p, pt, font_size=11.5, color=COLOR_DARK, space_after=Pt(8))

    # -------------------------------------------------------------
    # SLIDE 9: Fraud Detection & Image Forensics
    # -------------------------------------------------------------
    print("Building Slide 9: Fraud Detection & Image Forensics...")
    slide9 = prs.slides[8]
    for s in slide9.shapes:
        if s.name == "Text 2" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Fraud Detection & Image Forensics", font_size=22, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 6" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "EXIF Metadata Forensics", font_size=15, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 7" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            points = [
                "• Camera Hardware Inspection: Extracts camera make, lens model, and capture timestamp.",
                "• Tamper Detection: Flags presence of 'Adobe Photoshop', 'Canva', or 'Lightroom'.",
                "• Stripped Metadata Warning: Flags intentional stripping of EXIF tags typical of syndicates."
            ]
            for idx, pt in enumerate(points):
                p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                format_paragraph(p, pt, font_size=11, color=COLOR_DARK, space_after=Pt(3))
        elif s.name == "Text 10" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "64-Bit DCT Perceptual Hashing", font_size=15, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 11" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            points = [
                "• Resilient Fingerprinting: 2D-DCT transforms images into 64-bit binary hash invariant to scaling.",
                "• Hamming Distance Matching: Flags duplicate image reuse across multiple accounts (dist <= 7).",
                "• Telegram Syndicate Defense: Stops stock photo recycling from illicit refund channels."
            ]
            for idx, pt in enumerate(points):
                p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                format_paragraph(p, pt, font_size=11, color=COLOR_DARK, space_after=Pt(3))
        elif s.name == "Text 14" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Parcel Weight Telemetry", font_size=15, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 15" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            points = [
                "• Dispatch vs. Return Delta: Validates weight measured at fulfilment center against carrier scan.",
                "• Empty-Box Substitution: Intercepts high-value electronics returns missing internal weight.",
                "• Stone / Dummy Weight Check: Re-weighed at hub to prevent brick substitution scams."
            ]
            for idx, pt in enumerate(points):
                p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                format_paragraph(p, pt, font_size=11, color=COLOR_DARK, space_after=Pt(3))
        elif s.name == "Text 18" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Evidence Graph Synthesis: Verifiable physical facts supersede intuition—claims are decided on auditable proof, not black-box scores.", font_size=11.5, bold=True, color=COLOR_TEAL, align=PP_ALIGN.CENTER)

    # -------------------------------------------------------------
    # SLIDE 10: Economic Decision Optimization
    # -------------------------------------------------------------
    print("Building Slide 10: Economic Decision Optimization Model...")
    slide10 = prs.slides[9]
    for s in slide10.shapes:
        if s.name == "Text 2" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Economic Decision Optimization Model", font_size=22, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 4" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            formulas = [
                "• Core Philosophy: Don't just compute a fraud risk score—calculate the expected financial cost of every business action.",
                "• Cost(Approve) Formulation:\n   Cost(Approve) = Refund Value × P(fraud) + Reverse Logistics Shipping Cost",
                "• Cost(Investigate) Formulation:\n   Cost(Investigate) = Investigation Labor Cost + Customer Churn Risk × (1 - P(fraud)) × LTV",
                "• Autonomous Optimization Rule:\n   If Cost(Approve) < Cost(Investigate) -> Auto-Approve immediately (cheapest action even under minor uncertainty).",
                "• Doorstep Exchange Optimization:\n   For apparel fit issues, offering a free doorstep size exchange preserves ₹4,495 GMV at only ₹197 reverse courier cost."
            ]
            for idx, f in enumerate(formulas):
                p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                format_paragraph(p, f, font_size=13, color=COLOR_DARK, space_after=Pt(9))

    # -------------------------------------------------------------
    # SLIDE 11: Product Implementation & Live Consoles (Output Diagrams)
    # -------------------------------------------------------------
    print("Building Slide 11: Product Implementation & Live Consoles...")
    slide11 = prs.slides[10]
    # Remove old boxes on slide 11
    for s in list(slide11.shapes):
        if s.name == "Text 2" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Product Implementation & Live Consoles", font_size=22, bold=True, color=COLOR_TEAL)
        elif s.name not in ["Shape 0", "Shape 1", "Text 2", "Text 3"] and s.shape_type != pptx.enum.shapes.MSO_SHAPE_TYPE.PICTURE:
            remove_shape(s)

    # Embed two live screenshots side by side:
    fig1_path = os.path.join(ASSETS_DIR, "figure1_customer_portal.png")
    fig2_path = os.path.join(ASSETS_DIR, "figure2_case_file_detail.png")

    # Left: Customer Portal
    if os.path.exists(fig1_path):
        slide11.shapes.add_picture(fig1_path, 457200, 1150000, 3950000, 3100000)
        c1 = slide11.shapes.add_textbox(457200, 4300000, 3950000, 350000)
        format_paragraph(c1.text_frame.paragraphs[0], "Customer Portal: 1-Click Return Claim & Real-Time Status Tracker", font_size=11, bold=True, color=COLOR_TEAL, align=PP_ALIGN.CENTER)

    # Right: Investigator Console Detail View
    if os.path.exists(fig2_path):
        slide11.shapes.add_picture(fig2_path, 4736800, 1150000, 3950000, 3100000)
        c2 = slide11.shapes.add_textbox(4736800, 4300000, 3950000, 350000)
        format_paragraph(c2.text_frame.paragraphs[0], "Investigator Console: 3-Way Visual Inspector & Decision Math", font_size=11, bold=True, color=COLOR_TEAL, align=PP_ALIGN.CENTER)

    # -------------------------------------------------------------
    # SLIDE 12: Results & Challenges
    # -------------------------------------------------------------
    print("Building Slide 12: Results & Challenges...")
    slide12 = prs.slides[11]
    for s in slide12.shapes:
        if s.name == "Text 2" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Results & Challenges", font_size=22, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 6" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Empirical Results", font_size=16, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 7" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            results = [
                "• 94.8% Overall Classification Accuracy across multi-category test cases.",
                "• 96.4% Syndicate Fraud Precision achieved via 64-bit DCT pHash cross-matching.",
                "• 480ms End-to-End Processing Latency (sub-50ms hash database lookup).",
                "• +14.2% Net Merchant Margin Improvement by writing off cheap broken goods without return shipping.",
                "• Zero Customer Friction for verified loyal buyers with instant wallet refunds."
            ]
            for idx, r in enumerate(results):
                p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                format_paragraph(p, r, font_size=11.5, color=COLOR_DARK, space_after=Pt(4))
        elif s.name == "Text 10" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Operational Challenges", font_size=16, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 11" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            challenges = [
                "• Social Media Image Compression: WhatsApp/Instagram strip EXIF metadata legitimately, requiring secondary noise analysis.",
                "• Hinglish NLP Nuance: Regional colloquial expressions ('screen toot gaya') required custom regex tokenizers.",
                "• Cold-Start Customer Profiles: First-time shoppers lack behavioral baselines, necessitating heavier reliance on parcel weight."
            ]
            for idx, c in enumerate(challenges):
                p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                format_paragraph(p, c, font_size=11.5, color=COLOR_DARK, space_after=Pt(4))

    # -------------------------------------------------------------
    # SLIDE 13: Conclusion & Future Scope
    # -------------------------------------------------------------
    print("Building Slide 13: Conclusion & Future Scope...")
    slide13 = prs.slides[12]
    for s in slide13.shapes:
        if s.name == "Text 2" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            format_paragraph(tf.paragraphs[0], "Conclusion & Future Scope", font_size=22, bold=True, color=COLOR_TEAL)
        elif s.name == "Text 4" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            conclusions = [
                "• Conclusion:",
                "   - Demonstrated that evidence-based cognitive reasoning outperforms monolithic black-box fraud classifiers.",
                "   - Achieves balanced equilibrium: friction-free instant refunds for honest shoppers, and rigorous isolation for organized fraud rings.",
                "• Future Scope:",
                "   - Video Unboxing Verification: Vision Transformers (ViT) to inspect unboxing footage and verify unbroken security seals.",
                "   - Federated Hash Consortium: Zero-knowledge perceptual hash sharing across Indian retail platforms to stop cross-merchant fraud rings.",
                "   - Contextual Bandits: Reinforcement learning decision agents dynamically adjusting refund policies during festive peak sales."
            ]
            for idx, c in enumerate(conclusions):
                p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                is_head = c.startswith("• Conclusion:") or c.startswith("• Future Scope:")
                format_paragraph(p, c, font_size=13.5 if is_head else 12, bold=is_head, color=COLOR_TEAL if is_head else COLOR_DARK, space_after=Pt(4 if not is_head else 2))

    # -------------------------------------------------------------
    # SLIDE 14: THANK YOU
    # -------------------------------------------------------------
    print("Building Slide 14: THANK YOU...")
    slide14 = prs.slides[13]
    for s in slide14.shapes:
        if s.name == "TextBox 3" and s.has_text_frame:
            tf = s.text_frame
            tf.clear()
            p0 = tf.paragraphs[0]
            format_paragraph(p0, "THANK YOU", font_size=42, bold=True, color=COLOR_TEAL, align=PP_ALIGN.CENTER)
            p1 = tf.add_paragraph()
            format_paragraph(p1, "Questions & Discussion", font_size=20, bold=False, color=COLOR_SAGE, align=PP_ALIGN.CENTER, space_after=Pt(14))
            p2 = tf.add_paragraph()
            format_paragraph(p2, "REVERA AI: Cognitive Return & Refund Intelligence Engine", font_size=15, bold=True, color=COLOR_DARK, align=PP_ALIGN.CENTER)
            p3 = tf.add_paragraph()
            format_paragraph(p3, "Varun Kumar S (ENG23RA0022) | Brijesh Kumar B T (ENG23RA0004) | Siddu (ENG23RA0018)", font_size=12.5, bold=False, color=COLOR_GRAY, align=PP_ALIGN.CENTER)
            p4 = tf.add_paragraph()
            format_paragraph(p4, "Department of Artificial Intelligence & Robotics, School of Engineering, DSU", font_size=11.5, bold=False, color=COLOR_GRAY, align=PP_ALIGN.CENTER)

    # Save to workspace and downloads
    prs.save(OUTPUT_PPTX_WORKSPACE)
    print(f"Presentation saved to: {OUTPUT_PPTX_WORKSPACE} ({os.path.getsize(OUTPUT_PPTX_WORKSPACE)} bytes)")

    prs.save(OUTPUT_PPTX_DOWNLOADS)
    print(f"Presentation saved to: {OUTPUT_PPTX_DOWNLOADS} ({os.path.getsize(OUTPUT_PPTX_DOWNLOADS)} bytes)")

if __name__ == "__main__":
    build_presentation()
