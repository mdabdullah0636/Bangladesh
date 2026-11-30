import pytest
from bangladesh_sdk.config import SDKConfig


def test_online_requires_base_url():
    with pytest.raises(ValueError):
        SDKConfig(offline=False)
