
"""Resolve document pages using University of Yazd rules."""

from dataclasses import dataclass
from typing import List, Tuple

from .document_config import (
    PAGE_CATALOG,
    DOCUMENT_CONFIGS,
    PageDefinition,
)
from ..yazd.constants import DocumentType


@dataclass(frozen=True)
class ResolvedPage:
    """A page selected for a document."""

    page: PageDefinition
    required: bool
    is_chapter: bool

    @property
    def page_id(self):
        return self.page.page_id.replace("_SchoolResearch", "")

    @property
    def order(self):
        return self.page.order

    @property
    def title(self):
        return self.page.title


class PageResolver:
    """Select and order pages for a University of Yazd document."""

    def __init__(self, document_type):
        if not isinstance(document_type, DocumentType):
            document_type = DocumentType(document_type)

        if document_type not in DOCUMENT_CONFIGS:
            raise ValueError(
                "نوع سند پشتیبانی نمی‌شود: {}".format(document_type)
            )

        self.document_type = document_type
        self.config = DOCUMENT_CONFIGS[document_type]

    def _select_catalog_pages(self):
        """Apply document-specific page replacement rules."""

        selected = []

        specific_pages = [
            item
            for item in PAGE_CATALOG
            if item.document_type == self.document_type
        ]

        for page in PAGE_CATALOG:

            # A page with a document-specific version is replaced
            # by that version for the matching document type.
            has_specific_version = any(
                specific.page_id.startswith(page.page_id)
                and specific.page_id != page.page_id
                for specific in specific_pages
            )

            if page.document_type is None and has_specific_version:
                continue

            if page.document_type is not None:
                if page.document_type != self.document_type:
                    continue

            selected.append(page)

        return sorted(selected, key=lambda item: item.order)

    def get_available_pages(self):
        """Return pages available for optional page management."""

        pages = []

        for page in self._select_catalog_pages():

            if page.disabled:
                continue

            if page.page_id in self.config.excluded_pages:
                continue

            required = (
                page.page_id in self.config.required_pages
            )

            pages.append(
                ResolvedPage(
                    page=page,
                    required=required,
                    is_chapter=page.page_id.startswith("Chapter"),
                )
            )

        return pages

    def get_initial_pages(self):
        """Return pages included in the initial document."""

        return [
            item
            for item in self.get_available_pages()
            if item.required
        ]

    def get_optional_pages(self):
        """Return available pages not included initially."""

        return [
            item
            for item in self.get_available_pages()
            if not item.required
        ]

    def resolve(self):
        """Return the complete page plan."""

        return {
            "document_type": self.document_type,
            "initial_pages": self.get_initial_pages(),
            "optional_pages": self.get_optional_pages(),
            "available_pages": self.get_available_pages(),
        }


def resolve_document_pages(document_type):
    """Convenience function for resolving a document page plan."""

    return PageResolver(document_type).resolve()
