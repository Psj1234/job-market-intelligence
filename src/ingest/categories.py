from datetime import datetime, timezone

CATEGORIES: dict[str, list[str]] = {
    "data_analytics": [
        "data analyst",
        "data scientist",
        "business analyst",
        "analytics engineer",
    ],
    "software_engineering": [
        "software engineer",
        "backend developer",
    ],
    "marketing": [
        "marketing manager",
        "digital marketing",
    ],
    "sales": [
        "sales executive",
        "account executive",
    ],
    "finance": [
        "financial analyst",
        "accountant",
    ],
    "hr": [
        "hr executive",
        "talent acquisition",
    ],
    "design": [
        "ui ux designer",
        "product designer",
    ],
    "operations": [
        "operations manager",
        "supply chain analyst",
    ],
}

FREEHIRE_QUERIES: dict[str, str] = {
    "data_analytics": "data analyst",
    "software_engineering": "software engineer",
    "marketing": "marketing",
    "sales": "sales",
    "finance": "finance",
    "hr": "human resources",
    "design": "designer",
    "operations": "operations",
}

CATEGORY_ORDER: list[str] = list(CATEGORIES.keys())


def get_weekly_jsearch_categories(iso_week: int | None = None) -> list[str]:
    """Return 2 categories for the given ISO week, rotating through all 8 every 4 weeks."""
    if iso_week is None:
        iso_week = datetime.now(timezone.utc).isocalendar().week
    batch_count = len(CATEGORY_ORDER) // 2
    start = ((iso_week - 1) % batch_count) * 2
    return CATEGORY_ORDER[start : start + 2]
