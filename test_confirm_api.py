import sys

import requests
import keyring 

from app.api.constants import BASE_URL

SERVICE = "PyNegar"
TOKEN_KEY = "auth_token"

def main():
    if len(sys.argv) != 3:
        print("استفاده: python test_confirm_api.py <document_id> <status 1 یا 2>")
        return

    document_id = sys.argv[1]
    status = int(sys.argv[2])

    token = keyring.get_password(SERVICE, TOKEN_KEY)
    if not token:
        print("توکن ورود پیدا نشد. ابتدا وارد برنامه شو.")
        return

    url = "{}/document-confirmation/{}".format(BASE_URL, document_id)

    try:
        response = requests.post(
            url,
            json={"status": status},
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
    print("Response:", response.text[:300])


if __name__ == "__main__":
    main()