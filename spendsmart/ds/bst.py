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
        """Insert expense under its date. Duplicate date -> append to node.values."""

        # Empty tree, so the new node becomes the root.
        if self.root is None:
            self.root = BSTNode(key, value)
            self.size += 1
            return

        # Walk down the tree until we find the right spot    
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
                current.values.append(value)
                break

        self.size += 1


    def delete(self, key, value):
        """Remove one specific expense under that date.
        If the node becomes empty, remove the node (0, 1 or 2 children cases)."""
        raise NotImplementedError

    def in_order(self):
        """Return all expenses in chronological order (list)."""
        result = []
        self._in_order_helper(self.root, result)
        return result

    def _in_order_helper(self, node, result):
        # visit left, then this node, then right
        if node is None:
            return
        self._in_order_helper(node.left, result)
        for expense in node.values:
            result.append(expense)
        self._in_order_helper(node.right, result)

    def range_query(self, start, end):
        """Return all expenses with start <= date <= end. Skip subtrees that
        cannot contain matches: O(log n + k)."""
        result = []
        if start > end:
            return result
        self._range_helper(self.root, start, end, result)
        return result 

    def _range_helper(self, node, start, end, result):
        if node is None:
            return

        # Only look left if earlier dates could still be in range
        if start < node.key:
            self._range_helper(node.left, start, end, result)

        # This node itself is in range
        if start <= node.key <= end:
            for expense in node.values:
                result.append(expense)

        # Only look right if later dates could still be in range
        if node.key < end:
            self._range_helper(node.right, start, end, result)

    def __len__(self):
        return self.size
