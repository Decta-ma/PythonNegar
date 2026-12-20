from app.create_doc.page_resolver import PageResolver
from app.yazd.constants import DocumentType


for document_type in DocumentType:
    resolver = PageResolver(document_type)

    print("\n" + "=" * 50)
    print(document_type.name)

    print("\nInitial:")
    for page in resolver.get_initial_pages():
        print("  ", page.page_id)

    print("\nOptional:")
    for page in resolver.get_optional_pages():
        print("  ", page.page_id)