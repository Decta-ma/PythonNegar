import requests
import keyring

from app.api.constants import BASE_URL

SERVICE = "PyNegar"
TOKEN_KEY = "auth_token"
UNIVERSITY_ID = 3

ENDPOINTS = [
    "/get-data/maghalenegar/4/sardabir/1",
    "/get-data/maghalenegar/4/sardabir/2",
    "/get-data/maghalenegar/4/sardabir/3"
]


def check(token, path):
    url = BASE_URL + path
    print("=" * 50)
    print("GET", path)

    try:
        response = requests.get(
            url,
            headers={
                "Authorization": "Bearer {}".format(token),
                "Accept": "application/json",
            },
            timeout=30,
        )
    except requests.RequestException as exc:
        print("Connection error:", exc)
        return

    print("HTTP Status:", response.status_code)

    try:
        data = response.json()
    except ValueError:
        print("پاسخ JSON نیست:", response.text[:300])
        return

    if not isinstance(data, dict):
        print("Response type:", type(data).__name__)
        return

    print("status:", data.get("status"))
    print("message:", data.get("message"))

    for key, value in data.items():
        if isinstance(value, list):
            print("{}: count={}".format(key, len(value)))
            if value and isinstance(value[0], dict):
                first = value[0]
                print("  first id/name:", first.get("id"), first.get("name"))
                print("  first confirmation:", first.get("confirmation"))

    documents = data.get("documents") or []
    counts = {}

    for doc in documents:
        if not isinstance(doc, dict):
            continue
        c = doc.get("confirmation")
        counts[c] = counts.get(c, 0) + 1

    print("توزیع confirmation:", counts)
    ids = sorted(str(d.get("id")) for d in documents if isinstance(d, dict))
    print("ids:", ids)


def main():
    token = keyring.get_password(SERVICE, TOKEN_KEY)

    if not token:
        print("توکن ورود پیدا نشد. ابتدا وارد برنامه شو.")
        return

    for path in ENDPOINTS:
        check(token, path)


if __name__ == "__main__":
    main()