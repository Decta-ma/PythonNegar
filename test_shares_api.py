
import requests
import keyring

from app.api.constants import BASE_URL

SERVICE = "PyNegar"
TOKEN_KEY = "auth_token"


def main():
    token = keyring.get_password(SERVICE, TOKEN_KEY)

    if not token:
        print("توکن ورود پیدا نشد. ابتدا وارد برنامه شو.")
        return

    url = "{}/shares".format(BASE_URL)

    try:
        response = requests.get(
            url,
            headers={
                "Authorization": "Bearer {}".format(token),
                "Accept": "application/json",
            },
            timeout=30,
        )

        print("HTTP Status:", response.status_code)

        try:
            data = response.json()
        except ValueError:
            print("پاسخ سرور JSON نیست.")
            print("Response:", response.text[:500])
            return

        print("Response type:", type(data).__name__)

        if isinstance(data, dict):
            print("Response keys:", list(data.keys()))

            for key, value in data.items():
                if isinstance(value, list):
                    print("{}: list, count={}".format(key, len(value)))

                    if value and isinstance(value[0], dict):
                        print(
                            "{} first item keys: {}".format(
                                key,
                                list(value[0].keys()),
                            )
                        )
                else:
                    print("{}: {}".format(key, type(value).__name__))

        elif isinstance(data, list):
            print("Items count:", len(data))

            if data and isinstance(data[0], dict):
                print("First item keys:", list(data[0].keys()))

    except requests.RequestException as exc:
        print("Connection error:", exc)


if __name__ == "__main__":
    main()
