from spendsmart.ds.dynamic_list import DynamicList


class BSTNode:
    def __init__(self, key, value):
        self.key = key          # a datetime.date
        self.values = [value]   # several expenses can share the same date
        self.left = None
        self.right = None
        self.height = 1         # nodes on the longest path down from here


def _height(node):
    return node.height if node else 0


def _update_height(node):
    node.height = 1 + max(_height(node.left), _height(node.right))


def _rotate_right(node):
    """Lift the left child above node. Date order stays the same."""
    child = node.left
    node.left = child.right
    child.right = node
    _update_height(node)        # node is now lower, so update it first
    _update_height(child)
    return child


def _rotate_left(node):
    """Lift the right child above node (mirror of _rotate_right)."""
    child = node.right
    node.right = child.left
    child.left = node
    _update_height(node)
    _update_height(child)
    return child


def _rebalance(node):
    """Fix node if one side is 2 levels taller. Returns the subtree's new root."""
    _update_height(node)
    balance = _height(node.left) - _height(node.right)

    if balance > 1:             # left side too tall
        if _height(node.left.left) < _height(node.left.right):
            node.left = _rotate_left(node.left)      # left-right case
        return _rotate_right(node)

    if balance < -1:            # right side too tall
        if _height(node.right.right) < _height(node.right.left):
            node.right = _rotate_right(node.right)   # right-left case
        return _rotate_left(node)

    return node


def _remove_min(node):
    """Remove the smallest node. Returns (new subtree root, removed node)."""
    if node.left is None:
        return node.right, node
    node.left, smallest = _remove_min(node.left)
    return _rebalance(node), smallest


class BST:
    """Self-balancing (AVL) search tree keyed by date. Duplicate dates share node.values."""

    def __init__(self):
        self.root = None
        self.size = 0           # number of stored expenses

    def insert(self, key, value):
        """Insert expense under its date. Duplicate date -> append to node.values.
        Returns True if inserted, False if an expense with the same id is already
        stored under that date (nothing changes in that case). O(log n) to find
        the date, plus the duplicate-id check within that date."""
        old_size = self.size
        self.root = self._insert(self.root, key, value)
        return self.size > old_size

    def _insert(self, node, key, value):
        """Insert below node and return the (possibly new) subtree root."""
        if node is None:
            self.size += 1
            return BSTNode(key, value)

        if key < node.key:
            node.left = self._insert(node.left, key, value)
        elif key > node.key:
            node.right = self._insert(node.right, key, value)
        else:
            # Same date: refuse the same expense (same id) twice.
            if all(existing.id != value.id for existing in node.values):
                node.values.append(value)
                self.size += 1
            return node

        return _rebalance(node)     # runs on the way back up

    def build_from_sorted(self, pairs):
        """Fill an EMPTY tree from (date, expense) pairs already sorted by date.
        Builds a balanced tree directly (the middle date becomes the root), so
        there is no chain and no repeated walking down the tree. Time: O(n).
        Ids must be unique; this is not re-checked here."""
        if self.root is not None:
            raise ValueError("build_from_sorted needs an empty tree")

        # One node per distinct date; equal dates are next to each other.
        nodes = DynamicList()
        count = 0
        last = None
        for key, value in pairs:
            if last is not None and key < last.key:
                raise ValueError("pairs must be sorted by date")
            if last is not None and key == last.key:
                last.values.append(value)
            else:
                last = BSTNode(key, value)
                nodes.append(last)
            count += 1

        # Recursion is safe here: the depth is only about log2(n).
        def link(low, high):
            if low > high:
                return None
            mid = (low + high) // 2
            node = nodes.get(mid)
            node.left = link(low, mid - 1)
            node.right = link(mid + 1, high)
            _update_height(node)
            return node

        self.root = link(0, len(nodes) - 1)
        self.size = count

    def delete(self, key, value):
        """Remove one specific expense under that date.
        If the node becomes empty, remove the node and rebalance.
        Returns True if something was removed, False otherwise."""
        old_size = self.size
        self.root = self._delete(self.root, key, value)
        return self.size < old_size

    def _delete(self, node, key, value):
        """Delete below node and return the (possibly new) subtree root."""
        if node is None:
            return None

        if key < node.key:
            node.left = self._delete(node.left, key, value)
        elif key > node.key:
            node.right = self._delete(node.right, key, value)
        else:
            for i, existing in enumerate(node.values):
                if existing.id == value.id:
                    node.values.pop(i)
                    self.size -= 1
                    break

            # Other expenses share this date, so keep the node.
            if node.values:
                return node

            # Zero or one child: that child takes the node's place.
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left

            # Two children: the next date (smallest on the right) moves here.
            node.right, successor = _remove_min(node.right)
            node.key = successor.key
            node.values = successor.values

        return _rebalance(node)

    def in_order(self):
        """Return all expenses in chronological order (list).
        Uses a loop with a stack. O(n)."""
        result = []
        stack = []
        current = self.root

        while current is not None or len(stack) > 0:
            # Go as far left as possible, remembering the path.
            while current is not None:
                stack.append(current)
                current = current.left

            # Visit the node, then move to its right subtree.
            current = stack.pop()
            for expense in current.values:
                result.append(expense)
            current = current.right

        return result

    def range_query(self, start, end):
        """Return all expenses with start <= date <= end (both included), in
        chronological order. Skips subtrees that cannot contain matches.
        Time: O(log n + k), because the tree stays balanced."""
        result = []
        if start > end:
            return result

        stack = []
        current = self.root

        while current is not None or len(stack) > 0:
            while current is not None:
                stack.append(current)
                # Only look left if earlier dates could still be in range.
                if start < current.key:
                    current = current.left
                else:
                    current = None

            current = stack.pop()

            # This node and everything after it is too late: stop.
            if current.key > end:
                break

            # This node itself is in range.
            if current.key >= start:
                for expense in current.values:
                    result.append(expense)

            current = current.right

        return result

    def __len__(self):
        return self.size