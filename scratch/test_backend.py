import urllib.request
import json
import time

def test_api():
    base_url = "http://127.0.0.1:8000"
    
    print("Testing /api/simulation/start...")
    req_data = json.dumps({"routing_mode": "ai", "bg_vehicle_count": 40}).encode('utf-8')
    req = urllib.request.Request(
        f"{base_url}/api/simulation/start",
        data=req_data,
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode())
            print("Start response:", res)
    except Exception as e:
        print("Start failed:", e)
        return

    print("Waiting 3 seconds for simulation to run...")
    time.sleep(3)
    
    print("Testing /api/metrics...")
    try:
        with urllib.request.urlopen(f"{base_url}/api/metrics") as response:
            res = json.loads(response.read().decode())
            print("Active ambulance metrics:", res.get("active_ambulance"))
            print("History keys:", res.get("history").keys())
    except Exception as e:
        print("Metrics failed:", e)

    print("Testing /api/simulation/accident (injecting between 14 and 13)...")
    req_data = json.dumps({"start_node": 14, "end_node": 13, "active": True}).encode('utf-8')
    req = urllib.request.Request(
        f"{base_url}/api/simulation/accident",
        data=req_data,
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode())
            print("Accident inject response:", res)
    except Exception as e:
        print("Accident inject failed:", e)

    print("Waiting another 3 seconds...")
    time.sleep(3)

    print("Testing /api/simulation/stop...")
    req = urllib.request.Request(f"{base_url}/api/simulation/stop", data=b"")
    try:
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode())
            print("Stop response:", res)
    except Exception as e:
        print("Stop failed:", e)

if __name__ == "__main__":
    test_api()
