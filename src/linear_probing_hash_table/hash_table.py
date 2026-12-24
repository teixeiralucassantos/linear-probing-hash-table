"""An open-addressing hash table with linear probing - built from
scratch: every key lives directly in the table's own array (no
separate chains), and a collision is resolved by scanning forward
to the next slot, wrapping around at the end, until an empty or
matching slot is found.

Deletion uses a tombstone marker rather than clearing the slot
outright - clearing it would break the probe sequence for any
later key that was displaced past it during insertion, since
lookups stop at the first truly empty slot they see. Tombstones
accumulate over time and are only cleared out during a resize,
which is why both load factor *and* tombstone count can trigger
one.
"""

from __future__ import annotations

__all__ = ["LinearProbingHashTable"]

_TOMBSTONE = object()
_INITIAL_CAPACITY = 8
_MAX_LOAD_FACTOR = 0.6


class LinearProbingHashTable:
    """A hash table mapping integer keys to values via linear
    probing, resizing (and clearing tombstones) whenever the
    combined count of live entries and tombstones would exceed
    `_MAX_LOAD_FACTOR` of the table's capacity.
    """

    def __init__(self) -> None:
        self._capacity = _INITIAL_CAPACITY
        self._slots: list[object] = [None] * self._capacity
        self._size = 0
        self._tombstone_count = 0

    def __len__(self) -> int:
        return self._size

    def _probe_indices(self, key: int):
        start = key % self._capacity
        for offset in range(self._capacity):
            yield (start + offset) % self._capacity

    def _maybe_resize(self) -> None:
        if (self._size + self._tombstone_count) / self._capacity <= _MAX_LOAD_FACTOR:
            return

        old_slots = self._slots
        self._capacity *= 2
        self._slots = [None] * self._capacity
        self._size = 0
        self._tombstone_count = 0

        for slot in old_slots:
            if slot is not None and slot is not _TOMBSTONE:
                key, value = slot
                self.insert(key, value)

    def insert(self, key: int, value: int) -> None:
        self._maybe_resize()

        first_tombstone_index = None
        for index in self._probe_indices(key):
            slot = self._slots[index]
            if slot is None:
                target = first_tombstone_index if first_tombstone_index is not None else index
                if self._slots[target] is _TOMBSTONE:
                    self._tombstone_count -= 1
                self._slots[target] = (key, value)
                self._size += 1
                return
            if slot is _TOMBSTONE:
                if first_tombstone_index is None:
                    first_tombstone_index = index
                continue
            if slot[0] == key:
                self._slots[index] = (key, value)
                return

        raise RuntimeError("hash table is full and could not be resized")

    def search(self, key: int) -> int | None:
        for index in self._probe_indices(key):
            slot = self._slots[index]
            if slot is None:
                return None
            if slot is not _TOMBSTONE and slot[0] == key:
                return slot[1]
        return None

    def delete(self, key: int) -> bool:
        """Deletes `key` if present, returning whether it was
        found."""
        for index in self._probe_indices(key):
            slot = self._slots[index]
            if slot is None:
                return False
            if slot is not _TOMBSTONE and slot[0] == key:
                self._slots[index] = _TOMBSTONE
                self._size -= 1
                self._tombstone_count += 1
                return True
        return False
