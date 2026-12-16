from pathlib import Path
from io import BytesIO
from uuid import uuid4

import pandas as pd

from app.core.config import settings
from app.services.data_service import DATA_DIR, load_dataset


def get_blob_container():
    from azure.storage.blob import BlobServiceClient
    from azure.identity import DefaultAzureCredential
    from azure.core.exceptions import ResourceExistsError

    if settings.azure_storage_connection_string:
        service = BlobServiceClient.from_connection_string(
            settings.azure_storage_connection_string
        )
    elif settings.azure_storage_account_url:
        service = BlobServiceClient(
            account_url=settings.azure_storage_account_url,
            credential=DefaultAzureCredential()
        )
    else:
        raise RuntimeError("Azure Blob Storage configuration is missing")

    container = service.get_container_client(
        settings.azure_storage_container
    )

    try:
        container.create_container()
    except ResourceExistsError:
        pass

    return container


def save_dataset(content: bytes, original_name: str) -> str:
    filename = f"{uuid4().hex}.csv"

    if settings.storage_backend.lower() == "blob":
        container = get_blob_container()

        container.upload_blob(
            name=filename,
            data=content,
            overwrite=False
        )

        return f"blob://{filename}"

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    stored_path = DATA_DIR / filename
    stored_path.write_bytes(content)

    return str(stored_path)


def read_dataset(stored_path: str) -> pd.DataFrame:
    if stored_path.startswith("blob://"):
        blob_name = stored_path.removeprefix("blob://")

        container = get_blob_container()
        content = container.download_blob(blob_name).readall()

        return pd.read_csv(BytesIO(content))

    return load_dataset(stored_path)