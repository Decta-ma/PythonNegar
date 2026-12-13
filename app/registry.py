
"""رجیستری کارت‌های منو."""

from dataclasses import dataclass
from typing import Callable, Dict, List, Optional

# ترتیب تب‌ها (تنها جایی که نام تب‌ها تعریف می‌شود)
TAB_NAMES = [
    "شیوانگار",
    "مقاله‌نگار",
    "یزدنگار",
    "ازادنگار",
    "سردبیر",
    "مدیریت متن",
    "عنوان و ارجاع",
    "پانویس",
    "مدیریت منابع",
    "مدیریت سند",
    "ویراستاری",
    "ابزارها",
]

HIDDEN_TABS = {"شیوانگار", "یزدنگار", "ازادنگار"}


@dataclass(frozen=True)
class Card:
    tab: str
    title: str
    subtitle: str
    command: Optional[Callable]  # None => placeholder مخفی
    order: int = 100
    anchor: bool = False
    settings: Optional[Callable] = None


_CARDS: Dict[str, Dict[str, Card]] = {name: {} for name in TAB_NAMES}


def _add(new: Card) -> None:
    if new.tab not in _CARDS:
        raise ValueError(f"تب ناشناخته: {new.tab!r}")

    if new.title in _CARDS[new.tab]:
        raise ValueError(f"کارت تکراری در تب {new.tab!r}: {new.title!r}")

    _CARDS[new.tab][new.title] = new


def card(tab, title, subtitle="", *, order=100, anchor=False, settings=None):
    """دکوراتور: تابع fn(app) را به‌عنوان کارت قابل نمایش ثبت می‌کند."""

    def decorator(fn):
        _add(Card(tab, title, subtitle, fn, order, anchor, settings))
        return fn

    return decorator


def placeholder(tab, title, subtitle="", *, order=100):
    """ثبت جایگاه مخفی برای قابلیتی که هنوز پیاده‌سازی نشده است."""

    _add(Card(tab, title, subtitle, None, order))


def cards_for(tab: str) -> List[Card]:
    """برگرداندن کارت‌های واقعی و قابل نمایش یک تب."""

    return sorted(
        (
            card
            for card in _CARDS[tab].values()
            if card.command is not None
        ),
        key=lambda card: (card.order, card.title),
    )
