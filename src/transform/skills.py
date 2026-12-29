import re

SKILL_PATTERNS: dict[str, re.Pattern[str]] = {
    "sql": re.compile(r"\bsql\b", re.IGNORECASE),
    "python": re.compile(r"\bpython\b", re.IGNORECASE),
    "excel": re.compile(r"\bexcel\b", re.IGNORECASE),
    "power bi": re.compile(r"\bpower[- ]bi\b", re.IGNORECASE),
    "tableau": re.compile(r"\btableau\b", re.IGNORECASE),
    # Case-sensitive standalone capital R; excludes lowercase r, HR, and R&D.
    "r": re.compile(r"(?<![A-Za-z0-9&])R(?![A-Za-z0-9&])"),
    "pandas": re.compile(r"\bpandas\b", re.IGNORECASE),
    "numpy": re.compile(r"\bnumpy\b", re.IGNORECASE),
    "scikit-learn": re.compile(r"\bscikit[- ]learn\b", re.IGNORECASE),
    "machine learning": re.compile(r"\bmachine[- ]learning\b", re.IGNORECASE),
    "deep learning": re.compile(r"\bdeep[- ]learning\b", re.IGNORECASE),
    "statistics": re.compile(r"\bstatistics\b", re.IGNORECASE),
    "a/b testing": re.compile(r"\ba/b[- ]testing\b", re.IGNORECASE),
    "aws": re.compile(r"\baws\b", re.IGNORECASE),
    "azure": re.compile(r"\bazure\b", re.IGNORECASE),
    "gcp": re.compile(r"\bgcp\b", re.IGNORECASE),
    "spark": re.compile(r"\bspark\b", re.IGNORECASE),
    "airflow": re.compile(r"\bairflow\b", re.IGNORECASE),
    "dbt": re.compile(r"\bdbt\b", re.IGNORECASE),
    "etl": re.compile(r"\betl\b", re.IGNORECASE),
    "data visualisation": re.compile(r"\bdata[- ]visuali[sz]ation\b", re.IGNORECASE),
    "nlp": re.compile(r"\bnlp\b", re.IGNORECASE),
    "docker": re.compile(r"\bdocker\b", re.IGNORECASE),
    "git": re.compile(r"\bgit\b", re.IGNORECASE),
}

SKILL_ALIASES: dict[str, str] = {
    "powerbi": "power bi",
    "power bi": "power bi",
    "sklearn": "scikit-learn",
    "scikitlearn": "scikit-learn",
    "scikit learn": "scikit-learn",
    "data visualization": "data visualisation",
    "data visualisation": "data visualisation",
    "ab testing": "a/b testing",
    "a b testing": "a/b testing",
    "a/b testing": "a/b testing",
    "machine learning": "machine learning",
    "deep learning": "deep learning",
    "ms excel": "excel",
    "microsoft excel": "excel",
}


def normalise_skill(raw: str | None) -> str | None:
    """Normalise an external skill slug into our shared lowercase vocabulary."""
    if not raw or not isinstance(raw, str):
        return None
    cleaned = re.sub(r"[-_]+", " ", raw.strip().lower())
    cleaned = re.sub(r"\s+", " ", cleaned)
    if not cleaned:
        return None
    return SKILL_ALIASES.get(cleaned, cleaned)


def extract_skills(text: str | None) -> set[str]:
    """Return the set of canonical skill names matched in text."""
    if not text:
        return set()
    return {
        skill
        for skill, pattern in SKILL_PATTERNS.items()
        if pattern.search(text)
    }


def extract_job_skills(
    title: str | None,
    description: str | None,
) -> tuple[set[str], set[str]]:
    """Return (all_skills, title_only_skills) for one job posting."""
    title_skills = extract_skills(title)
    description_skills = extract_skills(description)
    all_skills = title_skills | description_skills
    title_only_skills = title_skills - description_skills
    return all_skills, title_only_skills
