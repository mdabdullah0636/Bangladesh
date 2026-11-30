"""Source download placeholder.

Implement source-specific downloads only with explicit terms, bounded requests,
checksums, and provenance recording.
"""


def download_source(source_id: str) -> None:
    raise NotImplementedError(f"No downloader registered for {source_id!r}")
