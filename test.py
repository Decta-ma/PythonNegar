import json

from app.editor_panel.logic import filter_pending, merge_documents
BASE_URL = "shivanegar.ir/api"

UNIVERSITY_ID = 4
url = "{}/get-data/article/{}/sardabir".format(BASE_URL, UNIVERSITY_ID)

# اگر نیاز به session یا هدر لاگین دارید، از همان شیء درخواست پروژه استفاده کنید
# مثلاً: response = app.api_request("GET", url, timeout=30)
import requests
response = requests.get(url, headers={"Authorization": "Bearer YOUR_TOKEN"}, timeout=30)

print("Status Code:", response.status_code)
print("Raw Response:\n", response.text)

data = response.json()
merged = merge_documents(data)
pending = filter_pending(merged)

print("Merged count:", len(merged))
print("Pending count:", len(pending))
print("Pending sample:", json.dumps(pending[:2], ensure_ascii=False, indent=2))