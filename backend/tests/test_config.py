"""Runtime configuration safety tests."""

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_production_rejects_development_and_example_jwt_secrets():
    with pytest.raises(ValidationError):
        Settings(
            APP_ENV="production",
            SECRET_KEY="local-development-only-change-me-32-bytes",
        )

    with pytest.raises(ValidationError):
        Settings(
            APP_ENV="production",
            SECRET_KEY="replace-with-a-unique-random-secret-of-at-least-32-characters",
        )


def test_production_accepts_a_custom_long_jwt_secret():
    settings = Settings(
        APP_ENV="production",
        SECRET_KEY="a-unique-random-production-key-value-0123456789",
    )
    assert settings.APP_ENV == "production"
