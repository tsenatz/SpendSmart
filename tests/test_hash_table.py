#  Contains different tests for the HashTable class in the spendsmart.ds module.

from spendsmart.ds.hash_table import HashTable
import pytest

# Test for basic functionality of the hash table
def test_empty_and_missing():
    table = HashTable()
    assert len(table) == 0
    assert table.get("missing") is None
    assert table.delete("missing") is False

# Test for adding, updating, and deleting entries in the hash table
def test_put_update_and_delete():
    table = HashTable()
    table.put("Food", 10)
    table.put("Food", 25)
    assert len(table) == 1
    assert table.get("Food") == 25
    assert table.contains("Food")
    assert table.delete("Food")
    assert not table.contains("Food")

# Test for collision handling and resizing of the hash table
def test_collision_and_resize():
    table = HashTable(2)
    table.put("a", 1)
    table.put("c", 3)
    assert table.get("a") == 1 and table.get("c") == 3
    for i in range(20): table.put("key" + str(i), i)
    assert table.capacity > 2
    for i in range(20): assert table.get("key" + str(i)) == i

# Test for deleting an entry from a chain in the hash table
def test_delete_from_chain():
    table = HashTable(1)
    table.put("first", 1); table.put("middle", 2); table.put("last", 3)
    assert table.delete("middle")
    assert table.get("first") == 1 and table.get("last") == 3

# Test for handling non-string keys in the hash table
def test_non_string_key():
    with pytest.raises(TypeError): HashTable().put(2, "x")
