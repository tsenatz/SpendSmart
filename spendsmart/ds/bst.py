from spendsmart.ds.dynamic_list import DynamicList


class BSTNode:
    def __init__(self, key, value):
        self.key = key          # a datetime.date
        self.values = [value]   # several expenses can share the same date
        self.left = None
        self.right = None


class BST:
    """Binary Search Tree keyed by date. Handles duplicate dates via node.values."""

    def __init__(self):
        self.root = None
        self.size = 0           # number of stored expenses

    def insert(self, key, value):
        """Insert expense under its date. Duplicate date -> append to node.values.
        Returns True if inserted, False if an expense with the same id is already
        stored under that date (nothing changes in that case)."""

        # Empty tree, so the new node becomes the root.
        if self.root is None:
            self.root = BSTNode(key, value)
            self.size += 1
            return True

        # Walk down the tree until we find the right spot.
        current = self.root
        while True:
            if key < current.key:
                if current.left is None:
                    current.left = BSTNode(key, value)
                    break
                current = current.left
            elif key > current.key:
                if current.right is None:
                    current.right = BSTNode(key, value)
                    break
                current = current.right
            else:
                # Same date: refuse the same expense (same id) twice.
                for existing in current.values:
                    if existing.id == value.id:
                        return False
                current.values.append(value)
                break

        self.size += 1
        return True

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
            return node

        self.root = link(0, len(nodes) - 1)
        self.size = count

    def delete(self, key, value):
        """Remove one specific expense under that date.
        If the node becomes empty, remove the node (0, 1 or 2 children cases).
        Returns True if something was removed, False otherwise."""

        # Step 1: find the node for this date, remembering its parent.
        parent = None
        current = self.root
        while current is not None and current.key != key:
            parent = current
            if key < current.key:
                current = current.left
            else:
                current = current.right
        if current is None:
            return False

        # Step 2: find the expense with the same id inside this node.
        index = -1
        for i in range(len(current.values)):
            if current.values[i].id == value.id:
                index = i
                break
        if index == -1:
            return False

        current.values.pop(index)
        self.size -= 1

        # Step 3: other expenses share this date, so keep the node.
        if len(current.values) > 0:
            return True

        # Step 4: the node is empty, so remove the node itself.
        if current.left is not None and current.right is not None:
            # Two children: find the in-order successor (smallest date in the
            # right subtree), copy it into this node, then remove its old spot.
            successor_parent = current
            successor = current.right
            while successor.left is not None:
                successor_parent = successor
                successor = successor.left

            current.key = successor.key
            current.values = successor.values

            if successor_parent.left is successor:
                successor_parent.left = successor.right
            else:
                successor_parent.right = successor.right
        else:
            # Zero or one child: the parent links straight to that child.
            if current.left is not None:
                child = current.left
            else:
                child = current.right

            if parent is None:
                self.root = child
            elif parent.left is current:
                parent.left = child
            else:
                parent.right = child

        return True

    def in_order(self):
        """Return all expenses in chronological order (list).
        Uses a loop with a stack instead of recursion, so a very long chain
        of dates cannot cause a RecursionError."""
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
        Time: O(log n + k) on a reasonably balanced tree, O(n) worst case
        if dates were inserted in sorted order (the tree becomes a chain)."""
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