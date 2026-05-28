import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from models import ProviderStore


DATA_PATH = Path(__file__).resolve().parent / "data" / "providers.json"


def load_provider_store(path: Path | None = None) -> ProviderStore:
    data_path = path or DATA_PATH
    with data_path.open("r", encoding="utf-8") as file:
        payload = json.load(file)
    return ProviderStore.model_validate(payload)


def save_provider_store(store: ProviderStore, path: Path | None = None) -> None:
    data_path = path or DATA_PATH
    data_path.parent.mkdir(parents=True, exist_ok=True)
    payload = store.model_dump(mode="json")

    with NamedTemporaryFile("w", encoding="utf-8", dir=data_path.parent, delete=False) as temp_file:
        json.dump(payload, temp_file, indent=2)
        temp_file.write("\n")
        temp_path = Path(temp_file.name)

    temp_path.replace(data_path)
