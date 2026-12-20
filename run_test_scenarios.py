import urllib.request
import json
import os
import io

BASE_URL = "http://localhost:5000"

def get_json(url):
    req = urllib.request.urlopen(url)
    return json.loads(req.read().decode('utf-8'))

orders = get_json(f"{BASE_URL}/api/orders")
print(f"Total orders available: {len(orders)}")

# Check existing returns
existing_returns = get_json(f"{BASE_URL}/api/admin/returns")
print(f"Existing returns in system: {len(existing_returns)}")

for r in existing_returns:
    print(f"Return {r.get('id')}: Order={r.get('order_id')}, Product={r.get('product_title')}, Status={r.get('status')}, Risk={r.get('risk_score')}")

# Save the detailed admin case files
os.makedirs("test_outputs/case_files", exist_ok=True)
for r in existing_returns:
    ret_id = r.get('id')
    detail = get_json(f"{BASE_URL}/api/admin/returns/{ret_id}")
    with open(f"test_outputs/case_files/{ret_id}.json", "w") as f:
        json.dump(detail, f, indent=2)
    print(f"Saved full case file detail for {ret_id}")
