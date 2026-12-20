import urllib.request
import json
import os

BASE_URL = "http://localhost:5000"

def get_json(url):
    try:
        req = urllib.request.urlopen(url)
        return json.loads(req.read().decode('utf-8'))
    except Exception as e:
        return {"error": str(e)}

def post_json(url, data):
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(data).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        res = urllib.request.urlopen(req)
        return json.loads(res.read().decode('utf-8'))
    except Exception as e:
        return {"error": str(e)}

print("Fetching orders from API...")
orders = get_json(f"{BASE_URL}/api/orders")
print(f"Total orders: {len(orders)}")

# Check returns
returns = get_json(f"{BASE_URL}/api/returns")
print(f"Total return cases: {len(returns)}")

# Save sample outputs
os.makedirs("test_outputs", exist_ok=True)
with open("test_outputs/orders_sample.json", "w") as f:
    json.dump(orders[:4], f, indent=2)

if returns and not isinstance(returns, dict):
    with open("test_outputs/returns_sample.json", "w") as f:
        json.dump(returns[:4], f, indent=2)
    print("Sample return case 0 ID:", returns[0].get('id'), returns[0].get('product_title'))

print("Test payloads extracted successfully!")
