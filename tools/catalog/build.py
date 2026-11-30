"""Build the workspace dataset catalog."""

from bangladesh_catalog.builder import build_catalog

if __name__ == "__main__":
    result = build_catalog("datasets", "build/catalog")
    print(f"Built {result['count']} dataset entries")
