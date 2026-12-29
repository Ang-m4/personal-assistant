import pytest
from pydantic import ValidationError

from app.core.settings import Settings


def test_weak_api_key_is_rejected_without_showing_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("API_KEY", "weak-key")

    with pytest.raises(ValidationError) as error:
        Settings(_env_file=None)

    assert "weak-key" not in str(error.value)
