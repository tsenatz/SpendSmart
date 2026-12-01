import pytest

from spendsmart.ds.dynamic_list import DynamicList


def make_list(*items):
    dl = DynamicList()
    for item in items:
        dl.append(item)
    return dl


def test_new_list_is_empty():
    assert len(DynamicList()) == 0


def test_capacity_zero_raises_value_error():
    with pytest.raises(ValueError):
        DynamicList(0)


def test_negative_capacity_raises_value_error():
    with pytest.raises(ValueError):
        DynamicList(-3)


def test_capacity_one_is_allowed_and_grows():
    dl = DynamicList(1)
    for i in range(10):
        dl.append(i)
    assert len(dl) == 10
    assert list(dl) == list(range(10))


def test_get_on_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        DynamicList().get(0)


def test_remove_at_on_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        DynamicList().remove_at(0)


def test_iterating_empty_list_gives_nothing():
    assert list(DynamicList()) == []


def test_append_increases_length():
    dl = DynamicList()
    dl.append("a")
    assert len(dl) == 1
    dl.append("b")
    assert len(dl) == 2


def test_get_returns_items_in_insertion_order():
    dl = make_list("a", "b", "c")
    assert dl.get(0) == "a"
    assert dl.get(1) == "b"
    assert dl.get(2) == "c"


def test_growing_past_capacity_keeps_all_items():
    dl = DynamicList(4)
    for i in range(5):
        dl.append(i)
    assert len(dl) == 5
    assert list(dl) == [0, 1, 2, 3, 4]


def test_growing_many_times_keeps_order():
    dl = DynamicList(2)
    for i in range(100):
        dl.append(i)
    assert len(dl) == 100
    assert list(dl) == list(range(100))
    assert dl.get(99) == 99


def test_duplicate_items_are_all_stored():
    dl = make_list("x", "x", "x")
    assert len(dl) == 3
    assert list(dl) == ["x", "x", "x"]


def test_none_can_be_stored_as_an_item():
    dl = make_list(None, 1)
    assert len(dl) == 2
    assert dl.get(0) is None


def test_get_index_equal_to_length_raises_index_error():
    dl = make_list("a", "b")
    with pytest.raises(IndexError):
        dl.get(2)


def test_get_negative_index_raises_index_error():
    dl = make_list("a", "b")
    with pytest.raises(IndexError):
        dl.get(-1)


def test_get_does_not_change_the_list():
    dl = make_list("a", "b")
    dl.get(0)
    assert len(dl) == 2
    assert list(dl) == ["a", "b"]


def test_remove_at_returns_the_removed_item():
    dl = make_list("a", "b", "c")
    assert dl.remove_at(1) == "b"


def test_remove_first_element_shifts_others_left():
    dl = make_list("a", "b", "c")
    dl.remove_at(0)
    assert list(dl) == ["b", "c"]
    assert len(dl) == 2


def test_remove_middle_element():
    dl = make_list("a", "b", "c", "d")
    dl.remove_at(2)
    assert list(dl) == ["a", "b", "d"]


def test_remove_last_element():
    dl = make_list("a", "b", "c")
    assert dl.remove_at(2) == "c"
    assert list(dl) == ["a", "b"]
    assert len(dl) == 2


def test_remove_only_element_leaves_empty_list():
    dl = make_list("a")
    assert dl.remove_at(0) == "a"
    assert len(dl) == 0
    assert list(dl) == []


def test_removed_slot_is_not_reachable_after_remove():
    dl = make_list("a", "b")
    dl.remove_at(1)
    with pytest.raises(IndexError):
        dl.get(1)


def test_remove_at_index_equal_to_length_raises_index_error():
    dl = make_list("a", "b")
    with pytest.raises(IndexError):
        dl.remove_at(2)


def test_remove_at_negative_index_raises_index_error():
    dl = make_list("a", "b")
    with pytest.raises(IndexError):
        dl.remove_at(-1)


def test_failed_remove_does_not_change_the_list():
    dl = make_list("a", "b")
    with pytest.raises(IndexError):
        dl.remove_at(5)
    assert list(dl) == ["a", "b"]


def test_append_after_remove_works():
    dl = make_list("a", "b", "c")
    dl.remove_at(0)
    dl.append("d")
    assert list(dl) == ["b", "c", "d"]


def test_remove_after_growing_works():
    dl = DynamicList(2)
    for i in range(10):
        dl.append(i)
    assert dl.remove_at(5) == 5
    assert list(dl) == [0, 1, 2, 3, 4, 6, 7, 8, 9]
    assert len(dl) == 9


def test_remove_everything_one_by_one_from_the_front():
    dl = make_list(1, 2, 3, 4, 5, 6)
    for expected in [1, 2, 3, 4, 5, 6]:
        assert dl.remove_at(0) == expected
    assert len(dl) == 0


def test_len_counts_items_not_capacity():
    dl = DynamicList(100)
    dl.append("a")
    assert len(dl) == 1


def test_iteration_only_walks_filled_part():
    dl = DynamicList(10)
    dl.append(1)
    dl.append(2)
    assert list(dl) == [1, 2]


def test_for_loop_works_and_keeps_insertion_order():
    dl = make_list("x", "y", "z")
    seen = []
    for item in dl:
        seen.append(item)
    assert seen == ["x", "y", "z"]


def test_can_iterate_twice():
    dl = make_list(1, 2, 3)
    assert list(dl) == [1, 2, 3]
    assert list(dl) == [1, 2, 3]
