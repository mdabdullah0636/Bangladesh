"""Import pipeline extension point."""


def import_dataset(source_path: str, dataset_id: str) -> None:
    raise NotImplementedError("Dataset import requires a dataset-specific mapping")
