
"""Сховище записів.

Дані живуть у пам'яті процесу і зникають після перезапуску.
"""

from datetime import UTC, datetime

from app.models import Item, ItemCreate, ItemUpdate


class ItemStorage:
    def __init__(self) -> None:
        self._items: dict[int, Item] = {}
        self._next_id = 1

    def add(self, payload: ItemCreate) -> Item:
        item = Item(
            id=self._next_id,
            created_at=datetime.now(UTC),
            **payload.model_dump(),
        )
        self._items[item.id] = item
        self._next_id += 1
        return item

    def list_all(self) -> list[Item]:
        return list(self._items.values())

    def get(self, item_id: int) -> Item | None:
        return self._items.get(item_id)

    def update(self, item_id: int, payload: ItemUpdate) -> Item | None:
        item = self.get(item_id)

        if item is None:
            return None

        changes = payload.model_dump(exclude_unset=True, exclude_none=True)

        updated_item = Item.model_validate({
            **item.model_dump(),
            **changes,
        })

        self._items[item_id] = updated_item
        return updated_item

    def delete(self, item_id: int) -> bool:
        if item_id not in self._items:
            return False

        del self._items[item_id]
        return True

    def clear(self) -> None:
        self._items.clear()
        self._next_id = 1


storage = ItemStorage()
