"""Country identity model."""

from .base import BangladeshModel


class Country(BangladeshModel):
    id: str
    code: str
    name: str
    name_bn: str
    name_en: str
    locale: str
