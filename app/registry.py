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
    "ابزارها و کتاب‌ها",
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
    icon: str = "file"
    visible: bool = False

_CARDS: Dict[str, Dict[str, Card]] = {
    name: {} for name in TAB_NAMES
}


def _add(new: Card) -> None:
    if new.tab not in _CARDS:
        raise ValueError(f"تب ناشناخته: {new.tab!r}")

    if new.title in _CARDS[new.tab]:
        raise ValueError(
            f"کارت تکراری در تب {new.tab!r}: {new.title!r}"
        )

    _CARDS[new.tab][new.title] = new


def card(
    tab,
    title,
    subtitle="",
    *,
    order=100,
    anchor=False,
    settings=None,
    icon="file",
):
    """دکوراتور: تابع fn(app) را به‌عنوان کارت قابل نمایش ثبت می‌کند."""

    def decorator(fn):
        _add(
            Card(
                tab=tab,
                title=title,
                subtitle=subtitle,
                command=fn,
                order=order,
                anchor=anchor,
                settings=settings,
                icon=icon,
            )
        )
        return fn

    return decorator

def placeholder(
    tab,
    title,
    subtitle="",
    *,
    order=100,
    visible=False,
    icon="file",
):
    """ثبت جایگاه برای قابلیتی که هنوز پیاده‌سازی نشده است."""

    _add(
        Card(
            tab=tab,
            title=title,
            subtitle=subtitle,
            command=None,
            order=order,
            visible=visible,
            icon=icon,
        )
    )

def cards_for(tab: str) -> List[Card]:
    """برگرداندن کارت‌های قابل نمایش یک تب."""

    return sorted(
        (
            item
            for item in _CARDS[tab].values()
            if item.command is not None or item.visible
        ),
        key=lambda item: (item.order, item.title),
    )