
import getpass
import json
import requests

BASE_URL = "http://127.0.0.1:8000/api/v1"

print("\n=== FinSensei Copilot Test Suite ===\n")

email = input("Enter your FinSensei login email: ")
password = getpass.getpass("Enter your password: ")

# Authenticate
try:
    auth_response = requests.post(
        f"{BASE_URL}/auth/login",
        data={
            "username": email,
            "password": password
        },
        timeout=15
    )
    auth_response.raise_for_status()
    token = auth_response.json()["access_token"]

except Exception as error:
    print(f"\nAuthentication failed: {error}")
    raise SystemExit(1)

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

tests = [
    ("Financial summary",
     "Give me my financial overview."),

    ("Category breakdown",
     "Show me my spending breakdown by category."),

    ("Monthly trends",
     "Show me my monthly spending trends."),

    ("Spending insights",
     "Give me insights about my spending."),

    ("Financial health",
     "What is my financial health score?"),

    ("Spending comparison",
     "Compare my spending."),

    ("Recommendations",
     "Give me financial recommendations."),

    ("Budgets",
     "Show me my budgets."),

    ("Savings goals",
     "Show me my savings goals."),

    ("Anomaly detection",
     "Show me my unusual transactions and explain why each one was flagged."),

    ("Expense forecast",
     "Forecast my expenses."),

    ("Spending segments",
     "Show me my spending segments.")
]


results = []

for name, question in tests:
    print(f"\nTesting: {name}")

    try:
        response = requests.post(
            f"{BASE_URL}/copilot/chat",
            headers=headers,
            json={"message": question},
            timeout=180
        )

        response.raise_for_status()
        data = response.json()

        answer = data.get("answer", "")
        tools_used = data.get("tools_used", [])

        print("\nModel:", data.get("model"))
        print("\nActual Copilot Response:\n")
        print(answer)

        passed = bool(answer.strip()) and bool(tools_used)

        results.append({
            "test": name,
            "status": "PASS" if passed else "CHECK",
            "tools": tools_used,
            "answer": answer
        })

        print(f"Status: {'PASS' if passed else 'CHECK'}")
        print(f"Tools: {tools_used}")

    except Exception as error:
        results.append({
            "test": name,
            "status": "FAIL",
            "tools": [],
            "answer": str(error)
        })

        print(f"Status: FAIL")
        print(f"Error: {error}")

print("\n\n========== FINAL TEST REPORT ==========\n")

for result in results:
    print(f"{result['status']} | {result['test']}")
    print(f"Tools: {result['tools']}")
    print("-" * 45)

passed = sum(r["status"] == "PASS" for r in results)
failed = sum(r["status"] == "FAIL" for r in results)
check = sum(r["status"] == "CHECK" for r in results)

print(f"\nTotal tests: {len(results)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Need review: {check}")

with open("copilot_test_results.json", "w", encoding="utf-8") as file:
    json.dump(results, file, indent=4, ensure_ascii=False)

print("\nFull responses saved to copilot_test_results.json")
