import random

from linear_probing_hash_table import LinearProbingHashTable


class TestLinearProbingHashTable:
    def test_insert_and_search(self):
        table = LinearProbingHashTable()
        items = [(10, 100), (20, 200), (5, 50), (15, 150), (25, 250)]
        for key, value in items:
            table.insert(key, value)
        for key, value in items:
            assert table.search(key) == value

    def test_searching_a_missing_key_returns_none(self):
        table = LinearProbingHashTable()
        table.insert(1, 10)
        assert table.search(999) is None

    def test_updating_an_existing_key_overwrites_its_value(self):
        table = LinearProbingHashTable()
        table.insert(10, 100)
        table.insert(10, 999)
        assert table.search(10) == 999
        assert len(table) == 1

    def test_delete_removes_a_key_and_returns_true(self):
        table = LinearProbingHashTable()
        table.insert(10, 100)
        assert table.delete(10) is True
        assert table.search(10) is None
        assert len(table) == 0

    def test_delete_of_a_missing_key_returns_false(self):
        table = LinearProbingHashTable()
        assert table.delete(999) is False

    def test_a_tombstone_does_not_break_the_probe_chain_for_other_keys(self):
        """The core correctness property of tombstone-based
        deletion: deleting a key that another key was displaced
        past during insertion must not make that other key
        unreachable."""
        table = LinearProbingHashTable()
        table.insert(10, 100)
        table.insert(10 + 8, 200)
        table.delete(10)
        assert table.search(10 + 8) == 200

    def test_reinserting_after_deletion_reuses_the_tombstone_slot(self):
        table = LinearProbingHashTable()
        table.insert(10, 100)
        table.delete(10)
        table.insert(10, 999)
        assert table.search(10) == 999

    def test_many_insertions_trigger_resizing_without_losing_entries(self):
        table = LinearProbingHashTable()
        for key in range(100):
            table.insert(key, key * 2)
        for key in range(100):
            assert table.search(key) == key * 2
        assert len(table) == 100


class TestRandomStressAgainstDict:
    def test_many_random_operation_sequences_match_dict_behavior(self):
        """The core correctness property: search results and size
        must match an independent Python dict, across many random
        sequences of inserts, deletes, and searches - exercising
        both resizing and tombstone accumulation under real,
        varied operations."""
        rng = random.Random(1)
        for _ in range(30):
            table = LinearProbingHashTable()
            reference = {}

            for _ in range(200):
                key = rng.randint(0, 100)
                choice = rng.random()
                if choice < 0.6:
                    value = rng.randint(0, 10000)
                    table.insert(key, value)
                    reference[key] = value
                elif choice < 0.9:
                    existed = key in reference
                    assert table.delete(key) == existed
                    if existed:
                        del reference[key]
                else:
                    assert table.search(key) == reference.get(key)

            for key, value in reference.items():
                assert table.search(key) == value
            assert len(table) == len(reference)
