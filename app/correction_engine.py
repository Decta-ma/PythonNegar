"""موتور اصلاح متن (معادل StringCorrection در شیوا نگار)."""

WD_FIND_STOP = 0
WD_REPLACE_ONE = 1
MAX_PER_RULE = 100_000


def _find_args(rule):
    return dict(
        FindText=rule.search,
        MatchCase=rule.match_case,
        MatchWholeWord=rule.whole_word,
        MatchWildcards=rule.wildcard,
        Forward=True,
        Wrap=WD_FIND_STOP,
        Format=False,
        MatchKashida=rule.kashida,
        MatchDiacritics=rule.diacritics,
        MatchAlefHamza=rule.alef_hamza,
    )


def _is_locked(rng):
    try:
        cc = rng.ParentContentControl
        return cc is not None and bool(cc.LockContents)
    except Exception:
        return False

def _is_placeholder(rng):
    """آیا این مورد داخل متن راهنمای قالب است؟"""
    try:
        cc = rng.ParentContentControl
        return cc is not None and bool(cc.ShowingPlaceholderText)
    except Exception:
        return False


def apply_rule(bounds, rule, decide=None):
    """
    یک قاعده روی یک محدوده.
    decide(text, replacement) -> "yes" / "no" / "stop"
    خروجی: (عوض‌شده، قفل یا ناموفق، توقف کاربر)
    """
    rng = bounds.Duplicate
    rng.Find.ClearFormatting()
    rng.Find.Replacement.ClearFormatting()

    changed = skipped = 0
    last_end = -1

    while rng.Start < bounds.End and changed + skipped < MAX_PER_RULE:
        if not rng.Find.Execute(**_find_args(rule)):
            break
        if not rng.InRange(bounds) or rng.End <= last_end:
            break

        if _is_placeholder(rng):
            pass  # متن راهنما: بی‌صدا رد شود
        elif _is_locked(rng):
            skipped += 1
        else:
            answer = decide(rng, rule.replace) if decide else "yes"
            if answer == "stop":
                return changed, skipped, True

            if answer == "yes":
                try:
                    rng.Collapse(1)  # wdCollapseStart
                    if rng.Find.Execute(
                        ReplaceWith=rule.replace,
                        Replace=WD_REPLACE_ONE,
                        **_find_args(rule),
                    ):
                        changed += 1
                    else:
                        skipped += 1
                except Exception:
                    skipped += 1

        last_end = rng.End
        rng.SetRange(last_end, bounds.End)

    return changed, skipped, False


def apply_rules(ranges, rules, progress=None, decide=None):
    changed = skipped = 0
    for index, rule in enumerate(rules, start=1):
        for bounds in ranges:
            done, missed, stop = apply_rule(bounds, rule, decide)
            if rule.count:
                changed += done
            skipped += missed
            if stop:
                return changed, skipped
        if progress:
            progress(index, len(rules))
    return changed, skipped