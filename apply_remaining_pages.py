# -*- coding: utf-8 -*-
"""Safely integrate the remaining University of Yazd page builders.

Run from the PythonNegar repository root after extracting this bundle.
The script validates every expected source anchor before writing anything.
"""

from __future__ import print_function

import shutil
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def fail(message):
    print("ERROR: {}".format(message))
    sys.exit(1)


def read_text(path):
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        fail("Cannot decode {} as UTF-8: {}".format(path, exc))
    newline = "\r\n" if b"\r\n" in raw else "\n"
    return text, newline


def replace_or_skip(text, old, new, marker, description):
    if marker in text:
        return text, False
    count = text.count(old)
    if count != 1:
        fail(
            "Expected exactly one anchor for {}, found {}. "
            "No project files have been written. Check your branch/source version."
            .format(description, count)
        )
    return text.replace(old, new, 1), True


def main():
    builder_source = ROOT / "remaining_page_builders.py"
    if not builder_source.is_file():
        fail("remaining_page_builders.py is missing. Extract the full ZIP into the repository root.")

    targets = {
        "generator": ROOT / "app" / "create_doc" / "document_generator.py",
        "config": ROOT / "app" / "create_doc" / "document_config.py",
        "wizard": ROOT / "app" / "ui_components" / "create_doc" / "wizard.py",
        "confirmation": ROOT / "app" / "ui_components" / "create_doc" / "steps" / "step_5_confirmation.py",
    }
    for key, path in targets.items():
        if not path.is_file():
            fail("Required file not found ({}): {}".format(key, path))

    # Read and validate all target files before writing any of them.
    content = {}
    newlines = {}
    for key, path in targets.items():
        content[key], newlines[key] = read_text(path)

    changes = {key: 0 for key in targets}

    # document_generator.py: import the page builder registry.
    content["generator"], changed = replace_or_skip(
        content["generator"],
        "from .page_dispatcher import PageDispatcher\n",
        "from .page_dispatcher import PageDispatcher\n"
        "from .remaining_page_builders import RemainingPageBuilders\n",
        "from .remaining_page_builders import RemainingPageBuilders",
        "document generator import",
    )
    changes["generator"] += int(changed)

    # Register all 20 remaining page handlers.
    content["generator"], changed = replace_or_skip(
        content["generator"],
        '        dispatcher.register(\n'
        '            "InTheNameOfAllah",\n'
        '            self._add_bismillah,\n'
        '        )\n\n'
        '        return dispatcher',
        '        dispatcher.register(\n'
        '            "InTheNameOfAllah",\n'
        '            self._add_bismillah,\n'
        '        )\n\n'
        '        # Register builders for the remaining University of Yazd pages.\n'
        '        remaining_builders = RemainingPageBuilders()\n'
        '        for page_id, handler in remaining_builders.handlers().items():\n'
        '            dispatcher.register(page_id, handler)\n\n'
        '        return dispatcher',
        "remaining_builders = RemainingPageBuilders()",
        "page builder dispatcher registration",
    )
    changes["generator"] += int(changed)

    # Add pages selected in the expanded confirmation UI.
    content["generator"], changed = replace_or_skip(
        content["generator"],
        '            # Preserve the original page order\n',
        '            # Add other optional pages selected in the confirmation step.\n'
        '            selected_optional_ids = set(\n'
        '                data.get("include_optional_pages", []) or []\n'
        '            )\n'
        '            already_selected_ids = {\n'
        '                page.page_id for page in pages_to_generate\n'
        '            }\n'
        '            for optional_page in self.page_plan["optional_pages"]:\n'
        '                if (\n'
        '                    optional_page.page_id in selected_optional_ids\n'
        '                    and optional_page.page_id not in already_selected_ids\n'
        '                ):\n'
        '                    pages_to_generate.append(optional_page)\n'
        '                    already_selected_ids.add(optional_page.page_id)\n\n'
        '            # Preserve the original page order\n',
        "selected_optional_ids = set(",
        "optional page selection integration",
    )
    changes["generator"] += int(changed)

    # Update Word fields after page content and headings have been added.
    content["generator"], changed = replace_or_skip(
        content["generator"],
        '            dispatcher.dispatch_all(\n'
        '                implemented_pages,\n'
        '                data,\n'
        '            )\n'
        '            self.builder.save(output_path)',
        '            dispatcher.dispatch_all(\n'
        '                implemented_pages,\n'
        '                data,\n'
        '            )\n\n'
        '            # Refresh TOC, indexes and bibliography fields in Word.\n'
        '            for word_field in self.builder.document.Fields:\n'
        '                try:\n'
        '                    word_field.Update()\n'
        '                except Exception:\n'
        '                    # A missing optional field must not abort document creation.\n'
        '                    pass\n\n'
        '            self.builder.save(output_path)',
        "for word_field in self.builder.document.Fields:",
        "Word field update integration",
    )
    changes["generator"] += int(changed)

    # document_config.py: enable the glossary page.
    content["config"], changed = replace_or_skip(
        content["config"],
        '        "Glossary", 26, "واژه‌نامه", "17_Glossary.docx",\n'
        '        disabled=True,\n'
        '    ),',
        '        "Glossary", 26, "واژه‌نامه", "17_Glossary.docx",\n'
        '    ),',
        '"Glossary", 26, "واژه‌نامه", "17_Glossary.docx",\n    ),',
        "enable glossary page",
    )
    changes["config"] += int(changed)

    # wizard.py: import catalog, collect optional selections, and create variables.
    content["wizard"], changed = replace_or_skip(
        content["wizard"],
        "from ...create_doc.document_generator import DocumentGenerator\n",
        "from ...create_doc.document_generator import DocumentGenerator\n"
        "from ...create_doc.document_config import PAGE_CATALOG\n",
        "from ...create_doc.document_config import PAGE_CATALOG",
        "wizard page catalog import",
    )
    changes["wizard"] += int(changed)

    content["wizard"], changed = replace_or_skip(
        content["wizard"],
        '        data["include_acknowledgment"] = self.include_acknowledgment.get()\n\n'
        '        return data',
        '        data["include_acknowledgment"] = self.include_acknowledgment.get()\n'
        '        data["include_optional_pages"] = [\n'
        '            page_id\n'
        '            for page_id, variable in self.optional_page_vars.items()\n'
        '            if variable.get()\n'
        '        ]\n\n'
        '        return data',
        'data["include_optional_pages"] = [',
        "collect optional page selections",
    )
    changes["wizard"] += int(changed)

    content["wizard"], changed = replace_or_skip(
        content["wizard"],
        '        self.include_acknowledgment = ctk.BooleanVar(value=False)\n\n'
        '        self.title("ساخت سند جدید")',
        '        self.include_acknowledgment = ctk.BooleanVar(value=False)\n'
        '        self.optional_page_vars = {\n'
        '            page.page_id: ctk.BooleanVar(value=False)\n'
        '            for page in PAGE_CATALOG\n'
        '        }\n\n'
        '        self.title("ساخت سند جدید")',
        "self.optional_page_vars = {",
        "initialize optional page variables",
    )
    changes["wizard"] += int(changed)

    # step_5_confirmation.py: add optional-page resolver imports.
    content["confirmation"], changed = replace_or_skip(
        content["confirmation"],
        'from .step_2_document_info import DOCUMENT_TYPES\n'
        'from .... import theme\n',
        'from .step_2_document_info import DOCUMENT_TYPES\n'
        'from ....create_doc.page_resolver import resolve_document_pages\n'
        'from ....yazd.constants import DOCUMENT_TYPE_MENU_FA\n'
        'from .... import theme\n',
        "from ....create_doc.page_resolver import resolve_document_pages",
        "confirmation step imports",
    )
    changes["confirmation"] += int(changed)

    # Render checkboxes for all other optional pages after the three existing ones.
    content["confirmation"], changed = replace_or_skip(
        content["confirmation"],
        '        self.preface_checkbox.grid(\n'
        '            row=4,\n'
        '            column=0,\n'
        '            sticky="e",\n'
        '            pady=(3, 3),\n'
        '        )\n\n'
        '        self._update_next_button()',
        '        self.preface_checkbox.grid(\n'
        '            row=4,\n'
        '            column=0,\n'
        '            sticky="e",\n'
        '            pady=(3, 3),\n'
        '        )\n\n'
        '        # Show every other optional page supported by the selected document type.\n'
        '        selected_label = self.wizard.document_type.get()\n'
        '        selected_type = next(\n'
        '            (\n'
        '                document_type\n'
        '                for document_type, label in DOCUMENT_TYPE_MENU_FA.items()\n'
        '                if label == selected_label\n'
        '            ),\n'
        '            None,\n'
        '        )\n\n'
        '        optional_pages = []\n'
        '        if selected_type is not None:\n'
        '            page_plan = resolve_document_pages(selected_type)\n'
        '            optional_pages = [\n'
        '                page\n'
        '                for page in page_plan["optional_pages"]\n'
        '                if page.page_id not in (\n'
        '                    "Dedication",\n'
        '                    "Acknowledgment",\n'
        '                    "Preface",\n'
        '                )\n'
        '            ]\n\n'
        '        self.optional_page_checkboxes = []\n'
        '        if optional_pages:\n'
        '            optional_heading = ctk.CTkLabel(\n'
        '                self.bottom_frame,\n'
        '                text="سایر صفحات اختیاری",\n'
        '                font=(theme.FONT_FAMILY, 12, "bold"),\n'
        '                text_color=theme.PRIMARY,\n'
        '                anchor="e",\n'
        '            )\n'
        '            optional_heading.grid(\n'
        '                row=5,\n'
        '                column=0,\n'
        '                sticky="ew",\n'
        '                pady=(12, 4),\n'
        '            )\n\n'
        '            for index, page in enumerate(optional_pages, 6):\n'
        '                variable = self.wizard.optional_page_vars[page.page_id]\n'
        '                checkbox = ctk.CTkCheckBox(\n'
        '                    self.bottom_frame,\n'
        '                    text="افزودن صفحه {}".format(page.title),\n'
        '                    variable=variable,\n'
        '                    font=(theme.FONT_FAMILY, 12),\n'
        '                    text_color=theme.TEXT_LIGHT,\n'
        '                    fg_color=theme.PRIMARY,\n'
        '                    hover_color=theme.PRIMARY_HOVER,\n'
        '                )\n'
        '                checkbox.grid(\n'
        '                    row=index,\n'
        '                    column=0,\n'
        '                    sticky="e",\n'
        '                    pady=(2, 3),\n'
        '                )\n'
        '                self.optional_page_checkboxes.append(checkbox)\n\n'
        '        self._update_next_button()',
        "self.optional_page_checkboxes = []",
        "optional-page confirmation checkboxes",
    )
    changes["confirmation"] += int(changed)

    # Ensure target module is not silently overwritten by a different version.
    builder_target = ROOT / "app" / "create_doc" / "remaining_page_builders.py"
    if builder_target.exists():
        existing, _ = read_text(builder_target)
        incoming, _ = read_text(builder_source)
        if existing != incoming:
            fail("{} already exists and differs from the bundle. Back it up and inspect before continuing.".format(builder_target))
    else:
        changes["generator"] += 0

    # All anchors are valid. Write files now, preserving each file's newline style.
    for key, path in targets.items():
        text = content[key]
        newline = newlines[key]
        if newline == "\r\n":
            text = text.replace("\r\n", "\n").replace("\n", "\r\n")
        path.write_bytes(text.encode("utf-8"))

    if not builder_target.exists():
        shutil.copyfile(builder_source, builder_target)

    print("Applied the remaining-page integration successfully.")
    print("Updated files:")
    for key, path in targets.items():
        if changes[key]:
            print("  - {} ({} edit(s))".format(path.relative_to(ROOT), changes[key]))
    if builder_target.exists():
        print("  - {} (20 page builders)".format(builder_target.relative_to(ROOT)))
    print("Next: python -m compileall app\\create_doc app\\ui_components\\create_doc")


if __name__ == "__main__":
    main()
