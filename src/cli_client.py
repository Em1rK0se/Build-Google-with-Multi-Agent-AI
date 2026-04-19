import urllib.request
import json
import time
import os

BASE_URL = "http://localhost:3600"

def call_api(endpoint, method="GET", data=None):
    try:
        req = urllib.request.Request(f"{BASE_URL}{endpoint}", method=method)
        if data:
            req.add_header('Content-Type', 'application/json')
            jsondata = json.dumps(data).encode('utf-8')
            response = urllib.request.urlopen(req, data=jsondata)
        else:
            response = urllib.request.urlopen(req)
        return json.loads(response.read().decode())
    except Exception as e:
        return {"error": str(e)}

def main():
    while True:
        print("\n" + "="*40)
        print("   GOOGLE IN A DAY: MULTI-AGENT CLI")
        print("="*40)
        print("1. Start Indexing (POST /index)")
        print("2. Search (GET /search)")
        print("3. View System Status (GET /status)")
        print("4. Exit")
        
        choice = input("\nSelect an option: ")

        if choice == "1":
            url = input("Enter Origin URL (e.g., https://www.iana.org): ")
            try:
                depth = int(input("Enter Depth (k): "))
                res = call_api("/index", "POST", {"origin": url, "k": depth})
                print(f"\n[API Response]: {res.get('message', res.get('error'))}")
            except ValueError:
                print("\n[Error]: Depth must be an integer.")
            input("\nPress Enter to return to menu...")

        elif choice == "2":
            query = input("Enter Search Query: ")
            res = call_api(f"/search?query={query}")
            results = res.get('results', [])
            print(f"\n[*] Found {len(results)} results for '{query}':")
            for r in results:
                print(f" -> URL: {r[0]}")
                print(f"    Origin: {r[1]} | Depth: {r[2]}")
            input("\nPress Enter to return to menu...")

        elif choice == "3":
            res = call_api("/status")
            print("\n--- System Telemetry ---")
            print(f"Processed URLs: {res.get('processed_count')}")
            print(f"Queue Depth:    {res.get('queue_depth')}")
            print(f"Back-Pressure:  {'ACTIVE' if res.get('is_throttled') else 'Idle'}")
            input("\nPress Enter to refresh...")

        elif choice == "4":
            print("Shutting down CLI...")
            break

if __name__ == "__main__":
    main()

     # python src/cli_client.py