class ExpenseManager:
    """Ties the structures together and keeps them IN SYNC:
        DynamicList  - all expenses in entry order
        HashTable    - category -> list/total of expenses
        BST          - date -> expenses
    Every add/edit/delete must update all three.
    """

    def __init__(self):
        raise NotImplementedError

    def add_expense(self, amount, category, date, description=""):
        raise NotImplementedError

    def delete_expense(self, expense_id):
        raise NotImplementedError

    def edit_expense(self, expense_id, **changes):
        raise NotImplementedError

    def category_total(self, category):
        raise NotImplementedError

    def monthly_total(self, year, month):
        raise NotImplementedError

    def highest_expense(self):
        raise NotImplementedError

    def lowest_expense(self):
        raise NotImplementedError

    def sorted_by(self, field):
        """field: 'amount' | 'date' | 'category'"""
        raise NotImplementedError

    def search(self, keyword):
        raise NotImplementedError
