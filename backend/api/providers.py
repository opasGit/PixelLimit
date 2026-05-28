from datetime import datetime, timezone
from typing import cast

from fastapi import APIRouter, HTTPException
from pydantic import ValidationError

import storage
from models import Provider, ProviderId, ProviderUpdateRequest, StoredProvider
from status_rules import build_provider, build_system_status


router = APIRouter()


@router.get("/status")
def get_status():
    store = storage.load_provider_store()
    return build_system_status(store, connection_mode="wifi")


@router.put("/providers/{provider_id}", response_model=Provider)
def update_provider(provider_id: str, update: ProviderUpdateRequest):
    store = storage.load_provider_store()
    if provider_id not in store.providers:
        raise HTTPException(status_code=404, detail=f"Provider '{provider_id}' not found")

    typed_provider_id = cast(ProviderId, provider_id)
    current = store.providers[typed_provider_id]
    merged = current.model_dump()
    for field in update.model_fields_set:
        merged[field] = getattr(update, field)
    merged["updatedAt"] = datetime.now(timezone.utc)

    try:
        store.providers[typed_provider_id] = StoredProvider.model_validate(merged)
    except ValidationError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    storage.save_provider_store(store)
    return build_provider(typed_provider_id, store.providers[typed_provider_id])
