"""Format parsers are added as source formats are approved."""


def parse_document(content: bytes, media_type: str):
    raise NotImplementedError(f"Unsupported source media type: {media_type}")
