import keyring, requests
from app.api.client import save_document
from app.article.models import Author, ArticleInfo
from app.article.config_builder import build_config

PATH = r"C:\Users\Decta\Documents\code\Python\PythonNegar\مقاله تست.docx"
class FakeApp:
    auth_token = keyring.get_password("PyNegar", "auth_token")

    def api_request(self, method, url, **kw):
        headers = {"Authorization": f"Bearer {self.auth_token}",
                   "Accept": "application/json"}
        return requests.request(method, url, headers=headers, **kw)


info = ArticleInfo("Ebtekar", "تست", "Test", [Author("الف", "A")])
cfg = build_config(info, "Test")

r1 = save_document(FakeApp(), "maghalenegar", PATH, cfg, name="Test")
print("جدید:", r1)

r2 = save_document(FakeApp(), "maghalenegar", PATH, cfg, doc_id=r1["id"])
print("آپدیت:", r2)

try:
    save_document(FakeApp(), "abc", PATH, cfg)
except KeyError as e:
    print("KeyError:", e)