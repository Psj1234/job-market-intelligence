import src.config


def test_database_url_is_non_empty_string():
    assert isinstance(src.config.DATABASE_URL, str)
    assert src.config.DATABASE_URL.strip() != ""
