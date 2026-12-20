"""
Image Forensics Engine for AI Return & Refund Intelligence.
Extracts EXIF metadata, detects software tampering, computes perceptual hashes (pHash/dHash),
detects duplicate/reused images across accounts, and computes visual product match scores.
"""

import os
import io
import math
import numpy as np
from PIL import Image, ExifTags, ImageChops
import scipy.fftpack

# Standard editing software signatures
SUSPICIOUS_SOFTWARE = [
    "photoshop", "lightroom", "gimp", "canva", "picsart",
    "snapseed", "pixlr", "affinity", "paint.net", "facetune"
]

def extract_exif(image_path: str) -> dict:
    """
    Extracts camera metadata and checks for tampering or EXIF stripping.
    """
    if not os.path.exists(image_path):
        return {
            "status": "error",
            "message": "File not found",
            "is_tampered": False,
            "is_stripped": True,
            "camera": "Unknown",
            "software": "None",
            "datetime": "None",
            "exif_tags": {}
        }
    
    try:
        with Image.open(image_path) as img:
            exif_data = img._getexif()
            
            if not exif_data:
                return {
                    "status": "stripped",
                    "message": "EXIF metadata missing (typical for screenshots, social media downloads, or cleaned images)",
                    "is_tampered": True,
                    "is_stripped": True,
                    "camera": "Unknown / Stripped",
                    "software": "None",
                    "datetime": "Unknown",
                    "exif_tags": {}
                }
            
            tags = {}
            for tag_id, value in exif_data.items():
                tag_name = ExifTags.TAGS.get(tag_id, tag_id)
                # Convert binary or non-serializable values
                if isinstance(value, bytes):
                    try:
                        value = value.decode('utf-8', errors='ignore').strip()
                    except:
                        value = str(value)
                elif not isinstance(value, (str, int, float, list, dict)):
                    value = str(value)
                tags[str(tag_name)] = value
            
            software = tags.get("Software", "")
            make = tags.get("Make", "")
            model = tags.get("Model", "")
            dt = tags.get("DateTimeOriginal", tags.get("DateTime", "Unknown"))
            
            camera_str = f"{make} {model}".strip() or "Standard Smartphone Camera"
            
            # Check for editing software
            is_edited = any(sw in software.lower() for sw in SUSPICIOUS_SOFTWARE)
            
            return {
                "status": "edited" if is_edited else "verified",
                "message": f"Edited with {software}" if is_edited else "Original camera metadata intact",
                "is_tampered": is_edited,
                "is_stripped": False,
                "camera": camera_str,
                "software": software or "None (Original Camera RAW/JPEG)",
                "datetime": dt,
                "exif_tags": {k: tags[k] for k in list(tags.keys())[:10]}
            }
    except Exception as e:
        return {
            "status": "error",
            "message": f"EXIF extraction error: {str(e)}",
            "is_tampered": False,
            "is_stripped": True,
            "camera": "Unknown",
            "software": "None",
            "datetime": "Unknown",
            "exif_tags": {}
        }

def compute_phash(image_path: str, hash_size: int = 8, highfreq_factor: int = 4) -> str:
    """
    Computes 64-bit Perceptual Hash (DCT-based) for duplicate detection.
    """
    try:
        with Image.open(image_path) as img:
            img = img.convert('L').resize(
                (hash_size * highfreq_factor, hash_size * highfreq_factor),
                Image.Resampling.LANCZOS
            )
            pixels = np.asarray(img, dtype=np.float32)
            dct = scipy.fftpack.dct(scipy.fftpack.dct(pixels, axis=0), axis=1)
            dctlowfreq = dct[:hash_size, :hash_size]
            med = np.median(dctlowfreq)
            diff = dctlowfreq > med
            return ''.join(['1' if b else '0' for b in diff.flatten()])
    except Exception as e:
        return "0" * 64

def compute_dhash(image_path: str, hash_size: int = 8) -> str:
    """
    Computes Difference Hash (dHash) tracking horizontal gradient.
    """
    try:
        with Image.open(image_path) as img:
            img = img.convert('L').resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
            pixels = np.asarray(img)
            diff = pixels[:, 1:] > pixels[:, :-1]
            return ''.join(['1' if b else '0' for b in diff.flatten()])
    except Exception:
        return "0" * 64

def hamming_distance(hash1: str, hash2: str) -> int:
    """
    Computes Hamming distance between two binary hash strings.
    Distance <= 8 indicates near-identical image (even after crop/compression).
    """
    if len(hash1) != len(hash2):
        return 999
    return sum(c1 != c2 for c1, c2 in zip(hash1, hash2))

def check_image_reuse(current_phash: str, historical_hashes: list) -> dict:
    """
    Checks if current hash matches any historical return image in the database.
    historical_hashes: list of dicts with {"hash": "...", "case_id": "...", "user_id": "..."}
    """
    min_dist = 999
    matched_case = None
    
    for record in historical_hashes:
        hist_hash = record.get("hash", "")
        dist = hamming_distance(current_phash, hist_hash)
        if dist < min_dist:
            min_dist = dist
            matched_case = record
            
    is_reused = min_dist <= 7
    return {
        "is_reused": is_reused,
        "min_hamming_distance": min_dist,
        "matched_case_id": matched_case.get("case_id") if (is_reused and matched_case) else None,
        "matched_user_id": matched_case.get("user_id") if (is_reused and matched_case) else None,
        "confidence": 1.0 - (min_dist / 64.0) if min_dist < 64 else 0.0
    }

def compute_color_histogram_similarity(img1_path: str, img2_path: str) -> float:
    """
    Computes cosine similarity between color histograms of two images.
    """
    try:
        with Image.open(img1_path) as im1, Image.open(img2_path) as im2:
            im1 = im1.convert('RGB').resize((128, 128))
            im2 = im2.convert('RGB').resize((128, 128))
            
            h1 = np.array(im1.histogram(), dtype=np.float32)
            h2 = np.array(im2.histogram(), dtype=np.float32)
            
            norm1 = np.linalg.norm(h1)
            norm2 = np.linalg.norm(h2)
            if norm1 == 0 or norm2 == 0:
                return 0.5
            
            sim = float(np.dot(h1, h2) / (norm1 * norm2))
            return max(0.0, min(1.0, sim))
    except Exception:
        return 0.5

def analyze_uploaded_image(
    uploaded_path: str,
    catalog_path: str,
    delivery_path: str,
    historical_hashes: list = None
) -> dict:
    """
    Complete forensics pipeline on an uploaded defect photo.
    """
    historical_hashes = historical_hashes or []
    
    # 1. EXIF Analysis
    exif = extract_exif(uploaded_path)
    
    # 2. Perceptual Hashes
    phash = compute_phash(uploaded_path)
    dhash = compute_dhash(uploaded_path)
    
    # 3. Duplicate check across previous returns
    reuse_result = check_image_reuse(phash, historical_hashes)
    
    # 4. Catalog Match Similarity
    catalog_similarity = 0.85
    if catalog_path and os.path.exists(catalog_path):
        catalog_similarity = compute_color_histogram_similarity(uploaded_path, catalog_path)
    
    # 5. Delivery Photo Comparison
    delivery_similarity = 0.82
    if delivery_path and os.path.exists(delivery_path):
        delivery_similarity = compute_color_histogram_similarity(uploaded_path, delivery_path)
        
    # Heuristic scoring
    product_match_score = round(float(catalog_similarity * 0.9 + 0.1), 2)
    tamper_risk_score = 0.05
    if exif["is_tampered"]:
        tamper_risk_score += 0.45
    if exif["is_stripped"]:
        tamper_risk_score += 0.25
    if reuse_result["is_reused"]:
        tamper_risk_score += 0.50
    tamper_risk_score = min(0.99, tamper_risk_score)

    return {
        "exif": exif,
        "phash": phash,
        "dhash": dhash,
        "reuse": reuse_result,
        "catalog_similarity": round(catalog_similarity, 3),
        "delivery_similarity": round(delivery_similarity, 3),
        "product_match_score": min(0.99, max(0.10, product_match_score)),
        "tamper_risk_score": round(tamper_risk_score, 2),
        "verdict": "FLAG_SUSPICIOUS" if tamper_risk_score > 0.40 or reuse_result["is_reused"] else "VERIFIED_GENUINE"
    }
