from datetime import date

from flask import Flask, request, jsonify
from spendsmart.manager import ExpenseManager  # change to your file's path

app = Flask(__name__)
manager = ExpenseManager()  # create once, not inside a route

def to_dict(e):
    if e is None:
        return None
    return {"id": e.id, "amount": e.amount, "category": e.category,
            "date": e.date.isoformat(), "description": e.description}

def body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValueError("Send a JSON object")
    if "date" in data:  # "2026-12-22" -> date object
        data["date"] = date.fromisoformat(data["date"])
    return data

@app.errorhandler(ValueError)
@app.errorhandler(TypeError)
def bad_input(error):
    return jsonify(error=str(error)), 400

@app.get("/expenses")
def list_expenses():
    keyword = request.args.get("search")
    field = request.args.get("sort")
    if keyword:
        items = manager.search(keyword)
    elif field:
        items = manager.sorted_by(field)
    else:
        items = manager.all_expenses()
    return jsonify([to_dict(e) for e in items])

@app.post("/expenses")
def add_expense():
    d = body()
    e = manager.add_expense(d.get("amount"), d.get("category"),
                            d.get("date"), d.get("description", ""))
    return jsonify(to_dict(e)), 201

@app.put("/expenses/<int:expense_id>")
def edit_expense(expense_id):
    e = manager.edit_expense(expense_id, **body())
    if e is None:
        return jsonify(error="Not found"), 404
    return jsonify(to_dict(e))

@app.delete("/expenses/<int:expense_id>")
def delete_expense(expense_id):
    if not manager.delete_expense(expense_id):
        return jsonify(error="Not found"), 404
    return "", 204

@app.get("/summary")
def summary():
    year = request.args.get("year", type=int)
    month = request.args.get("month", type=int)
    return jsonify(
        monthly_total=manager.monthly_total(year, month),
        highest=to_dict(manager.highest_expense()),
        lowest=to_dict(manager.lowest_expense()),
    )

@app.get("/categories/<category>/total")
def category_total(category):
    return jsonify(total=manager.category_total(category))

@app.get("/expenses/<int:expense_id>")
def get_expense(expense_id):
    e = manager.get_expense(expense_id)
    if e is None:
        return jsonify(error="Not found"), 404
    return jsonify(to_dict(e))

if __name__ == "__main__":
    app.run(debug=True, threaded=False)  # one request at a time
