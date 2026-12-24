# linear-probing-hash-table

An open-addressing hash table with linear probing - built
entirely from scratch: every key lives directly in the table's
own array, and a collision is resolved by scanning forward to the
next slot, wrapping around, until an empty or matching slot is
found.

## Decisions worth knowing

- **Deletion uses a tombstone marker rather than clearing the
  slot outright** - clearing it would break the probe sequence
  for any later key that was displaced past it during insertion,
  since a lookup stops the moment it hits a truly empty slot. A
  tombstone keeps the probe chain intact while still freeing the
  slot for reuse.
- **An insert that encounters a tombstone before finding the key
  (or an empty slot) remembers that tombstone's position** and
  reuses it instead of continuing to a later empty slot, which is
  what reclaims tombstone space during ordinary insertion rather
  than only during a resize.
- **Resizing is triggered by live entries *plus* tombstones**
  exceeding the load-factor threshold, not just live entries -
  without counting tombstones too, a table with many deletions
  and few net insertions could have its probe chains grow
  arbitrarily long even while reporting a low "load factor" of
  live entries alone.
- **A resize clears every tombstone**, since every entry is
  reinserted into the fresh, larger table from scratch - this is
  the only point where tombstones are actually removed rather
  than just reused.

## Usage

```python
from linear_probing_hash_table import LinearProbingHashTable

cache = LinearProbingHashTable()
cache.insert(1001, "alice")
cache.delete(1001)
cache.search(1001)   # None
```

## Tests

`pytest` (9 tests) plus an end-to-end demo: a session-cache
scenario combining resizing and deletion, a dedicated tombstone-
does-not-break-other-keys test, a tombstone-slot-reuse case, and
30 random trials (200 mixed insert/delete/search operations each)
matched against an independent Python `dict`.

- `test_a_tombstone_does_not_break_the_probe_chain_for_other_keys`
  specifically targets the one subtle way a naive "just clear the
  slot" deletion would silently corrupt the table.
- `test_many_random_operation_sequences_match_dict_behavior` is
  the strongest available correctness check - confirming search
  results and size always agree with the simpler Python built-in,
  across many random sequences that exercise resizing and
  tombstone accumulation together.

## Known limitations

- No support for shrinking the table back down after many
  deletions - capacity only ever grows.
- Only integer keys are supported, via Python's own modulo-based
  hashing; a general-purpose table would hash arbitrary hashable
  objects.
