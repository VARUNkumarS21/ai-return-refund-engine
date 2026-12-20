"""
Network & Ring Detector.
Builds an in-memory graph linking accounts, addresses, device fingerprints,
and phone numbers to uncover multi-account fraud rings and syndicated clusters.
"""

from collections import defaultdict

class FraudNetworkGraph:
    def __init__(self):
        # Maps entity values to set of user IDs
        self.device_to_users = defaultdict(set)
        self.phone_to_users = defaultdict(set)
        self.address_to_users = defaultdict(set)
        self.pincode_to_users = defaultdict(set)
        self.user_profiles = {}
        
    def register_user(self, user_id: str, profile: dict):
        """Registers a user profile and updates bipartite link graph."""
        self.user_profiles[user_id] = profile
        
        device = profile.get("device_fingerprint")
        phone = profile.get("phone")
        address = profile.get("address")
        pincode = profile.get("pincode")
        
        if device:
            self.device_to_users[device].add(user_id)
        if phone:
            self.phone_to_users[phone].add(user_id)
        if address:
            # Normalized address string
            norm_addr = address.lower().replace(",", "").replace(".", "").strip()
            self.address_to_users[norm_addr].add(user_id)
        if pincode:
            self.pincode_to_users[pincode].add(user_id)

    def analyze_user_network(self, user_id: str) -> dict:
        """
        Analyzes account clustering, shared entities, and ring indicators for a user.
        """
        profile = self.user_profiles.get(user_id, {})
        device = profile.get("device_fingerprint")
        phone = profile.get("phone")
        address = profile.get("address", "")
        norm_addr = address.lower().replace(",", "").replace(".", "").strip() if address else None
        
        shared_device_users = set(self.device_to_users.get(device, [])) - {user_id}
        shared_phone_users = set(self.phone_to_users.get(phone, [])) - {user_id}
        shared_addr_users = set(self.address_to_users.get(norm_addr, [])) - {user_id} if norm_addr else set()
        
        all_linked = list(shared_device_users | shared_phone_users | shared_addr_users)
        
        # Calculate cluster risk
        is_ring_suspect = len(shared_device_users) > 0 or len(shared_addr_users) >= 2
        ring_risk_multiplier = 1.0
        if shared_device_users:
            ring_risk_multiplier += 0.45 * len(shared_device_users)
        if shared_addr_users:
            ring_risk_multiplier += 0.30 * len(shared_addr_users)
            
        return {
            "user_id": user_id,
            "has_linked_accounts": len(all_linked) > 0,
            "linked_users_count": len(all_linked),
            "linked_user_ids": all_linked,
            "shared_device": list(shared_device_users),
            "shared_phone": list(shared_phone_users),
            "shared_address": list(shared_addr_users),
            "is_ring_suspect": is_ring_suspect,
            "ring_risk_multiplier": min(2.5, round(ring_risk_multiplier, 2)),
            "graph_summary": (
                f"Linked to {len(all_linked)} account(s) via "
                f"{'Device ID, ' if shared_device_users else ''}"
                f"{'Address, ' if shared_addr_users else ''}"
                f"{'Phone' if shared_phone_users else ''}"
            ).rstrip(", ") if all_linked else "Isolated clean account network node."
        }

# Global singleton instance
network_graph = FraudNetworkGraph()
