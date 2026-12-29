"""تأیید تک‌به‌تک پیشنهادها روی موتور اصلاح."""

try:
    from .correction_engine import apply_rules
    from .ui_components.revision_dialog import RevisionDialog
except ImportError:
    from app.correction_engine import apply_rules
    from app.ui_components.revision_dialog import RevisionDialog


def review_rules(targets, rules, parent, progress=None):
    dialog = RevisionDialog(parent)
    accept_all = False
    number = 0

    def decide(rng, replacement):
        nonlocal accept_all, number
        if accept_all:
            return "yes"

        try:
            rng.Select()
            rng.Application.ActiveWindow.ScrollIntoView(rng, True)
        except Exception:
            pass  # بعضی بخش‌ها مثل سرصفحه شاید قابل انتخاب نباشند

        number += 1
        choice = dialog.ask(
            original=rng.Text,
            replacement=replacement,
            current=number,
            total=0,
        )
        if choice == "accept_all":
            accept_all = True
            return "yes"
        return {"accept": "yes", "reject": "no"}.get(choice, "stop")

    try:
        return apply_rules(targets, rules, progress, decide)
    finally:
        dialog.close()