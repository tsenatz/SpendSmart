# Contains unit tests for the HashTable class in spendsmart.ds.hash_table.

import pytest

from spendsmart.ds.hash_table import HashTable


def test_empty_table_defaults_and_missing():
    table = HashTable()
    assert len(table) == 0
    assert table.get("missing") is None
    assert table.delete("missing") is False
    assert table.contains("missing") is False
    assert table.keys() == []


def test_invalid_capacity_raises_value_error():
    with pytest.raises(ValueError):
        HashTable(0)
    with pytest.raises(ValueError):
        HashTable(-4)
    with pytest.raises(ValueError):
        HashTable(True)


def test_put_overwrite_and_delete():
    table = HashTable()
    table.put("Food", 10)
    table.put("Food", 25)
    assert len(table) == 1
    assert table.get("Food") == 25
    assert table.contains("Food")
    assert table.keys() == ["Food"]

    assert table.delete("Food") is True
    assert len(table) == 0
    assert not table.contains("Food")
    assert table.get("Food") is None
    assert table.keys() == []
    assert table.delete("Food") is False


def test_keys_are_case_sensitive():
    table = HashTable()
    table.put("Food", 50.0)
    table.put("food", 15.0)
    assert len(table) == 2
    assert table.get("Food") == 50.0
    assert table.get("food") == 15.0
    assert table.delete("Food") is True
    assert len(table) == 1
    assert table.contains("food")
    assert not table.contains("Food")


def test_falsy_and_none_values_with_contains():
    table = HashTable()
    table.put("Zero", 0.0)
    table.put("Empty", None)
    assert table.contains("Zero") is True
    assert table.get("Zero") == 0.0
    assert table.contains("Empty") is True
    assert table.get("Empty") is None


def test_collision_and_resize_preserves_all_keys():
    table = HashTable(2)
    table.put("a", 1)
    table.put("c", 3)
    assert table.get("a") == 1 and table.get("c") == 3

    for i in range(20):
        table.put("key" + str(i), i)

    assert table.capacity > 2
    assert len(table) == 22
    keys = table.keys()
    assert len(keys) == 22
    assert "a" in keys and "c" in keys
    for i in range(20):
        assert table.get("key" + str(i)) == i
        assert ("key" + str(i)) in keys


def test_delete_head_middle_and_tail_from_chain():
    table = HashTable(1)
    table.put("first", 1)
    table.put("middle", 2)
    table.put("last", 3)

    # Overwriting inside a chain keeps length and neighbors intact
    table.put("middle", 20)
    assert len(table) == 3
    assert table.get("middle") == 20

    # Delete middle, then head, then tail
    assert table.delete("middle") is True
    assert len(table) == 2
    assert table.get("first") == 1 and table.get("last") == 3

    assert table.delete("first") is True
    assert len(table) == 1
    assert table.keys() == ["last"]

    assert table.delete("last") is True
    assert len(table) == 0
    assert table.keys() == []


def test_non_string_keys_raise_type_error():
    table = HashTable()
    with pytest.raises(TypeError):
        table.put(2, "x")
    with pytest.raises(TypeError):
        table.get(2)
    with pytest.raises(TypeError):
        table.delete(2)
    with pytest.raises(TypeError):
        table.contains(2)
