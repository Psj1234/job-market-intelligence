from src.transform import skills

EXPECTED_SKILLS = {
    "sql",
    "python",
    "excel",
    "power bi",
    "tableau",
    "r",
    "pandas",
    "numpy",
    "scikit-learn",
    "machine learning",
    "deep learning",
    "statistics",
    "a/b testing",
    "aws",
    "azure",
    "gcp",
    "spark",
    "airflow",
    "dbt",
    "etl",
    "data visualisation",
    "nlp",
    "docker",
    "git",
}


def test_skill_patterns_match_exact_24_skills():
    assert set(skills.SKILL_PATTERNS.keys()) == EXPECTED_SKILLS
    assert len(skills.SKILL_PATTERNS) == 24


def test_extract_skills_handles_variants_and_case():
    text = (
        "Need SQL, Python, Power-BI, Tableau, Scikit Learn, Machine-Learning, "
        "Deep-Learning, A/B-Testing, and Data Visualization with AWS, Azure, GCP."
    )
    found = skills.extract_skills(text)
    assert found == {
        "sql",
        "python",
        "power bi",
        "tableau",
        "scikit-learn",
        "machine learning",
        "deep learning",
        "a/b testing",
        "data visualisation",
        "aws",
        "azure",
        "gcp",
    }


def test_extract_skills_respects_word_boundaries_and_capital_r():
    false_positive_text = (
        "Digital HR team doing R&D with legitimate laws and lower-case r skills."
    )
    assert skills.extract_skills(false_positive_text) == set()

    positive_text = "Strong experience in R, Python, R/SQL, and Git."
    assert skills.extract_skills(positive_text) == {"r", "python", "sql", "git"}


def test_extract_job_skills_handles_none_and_tracks_title_only():
    all_found, title_only = skills.extract_job_skills(None, None)
    assert all_found == set()
    assert title_only == set()

    all_found, title_only = skills.extract_job_skills(
        "Senior Tableau & SQL Analyst",
        "Build dashboards in SQL and Python with dbt and Airflow.",
    )
    assert all_found == {"tableau", "sql", "python", "dbt", "airflow"}
    assert title_only == {"tableau"}
