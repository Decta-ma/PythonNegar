
"""Dispatch resolved document pages to their page builders."""


class PageDispatcher:
    """Route each resolved page to its registered builder."""

    def __init__(self, builder):
        self.builder = builder
        self._handlers = {}

    def register(self, page_id, handler):
        """Register a handler for a page identifier."""

        if not callable(handler):
            raise TypeError("Page handler must be callable.")

        self._handlers[page_id] = handler

    def unregister(self, page_id):
        """Remove a registered page handler."""

        self._handlers.pop(page_id, None)

    def supports(self, page_id):
        """Check whether a page has a registered handler."""

        return page_id in self._handlers

    def dispatch(self, resolved_page, data):
        """Build one resolved page."""

        page_id = resolved_page.page_id

        handler = self._handlers.get(page_id)

        if handler is None:
            raise NotImplementedError(
                "Page builder is not implemented: {}".format(page_id)
            )

        return handler(self.builder, data, resolved_page)

    def dispatch_all(self, pages, data):
        """Build pages in the exact order supplied by the resolver."""

        results = []

        for page in pages:
            results.append(self.dispatch(page, data))

        return results
