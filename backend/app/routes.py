from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from fastapi.encoders import jsonable_encoder
from bson import ObjectId

from .db import db

router = APIRouter()

class Item(BaseModel):
    title: str
    description: str | None = None


@router.get("/items")
async def get_items():
    items_cursor = db.items.find()
    items = []
    async for item in items_cursor:
        item["id"] = str(item.pop("_id"))
        items.append(item)
    return items


@router.post("/items", status_code=201)
async def create_item(item: Item):
    doc = jsonable_encoder(item)
    result = await db.items.insert_one(doc)
    created = await db.items.find_one({"_id": result.inserted_id})
    if created:
        created["id"] = str(created.pop("_id"))
        return created
    raise HTTPException(status_code=500, detail="Item creation failed")


@router.put("/items/{item_id}")
async def update_item(item_id: str, item: Item):
    try:
        oid = ObjectId(item_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid item ID")

    update_result = await db.items.update_one({"_id": oid}, {"$set": jsonable_encoder(item)})
    if update_result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Item not found")
    updated = await db.items.find_one({"_id": oid})
    updated["id"] = str(updated.pop("_id"))
    return updated


@router.delete("/items/{item_id}", status_code=204)
async def delete_item(item_id: str):
    try:
        oid = ObjectId(item_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid item ID")

    delete_result = await db.items.delete_one({"_id": oid})
    if delete_result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Item not found")
    return None
