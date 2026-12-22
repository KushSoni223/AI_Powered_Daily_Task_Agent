from app.core.config import Settings


def test_default_access_token_lifetime_is_one_day(monkeypatch):
    monkeypatch.delenv("ACCESS_TOKEN_EXPIRE_MINUTES", raising=False)

    assert Settings().ACCESS_TOKEN_EXPIRE_MINUTES == 24 * 60
