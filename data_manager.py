from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
MENU_FILE = BASE_DIR / "menu.json"
BALANCE_FILE = BASE_DIR / "balance.json"
FOOD_FILE = BASE_DIR / "food.json"
MEAL_BUDGET_FILE = BASE_DIR / "meal_budget.json"

DEFAULT_DAILY_BUDGET = 12.00
DEFAULT_WEEKLY_BUDGET = 60.00
DEFAULT_LOW_BALANCE_ALERT = 20.00


def _read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _write_json(path: Path, data: Any) -> None:
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def load_menu() -> list[dict[str, Any]]:
    raw = _read_json(MENU_FILE, [])
    menu: list[dict[str, Any]] = []
    for item in raw:
        menu.append(
            {
                "id": str(item["id"]),
                "name": str(item["name"]),
                "category": str(item.get("category", "Other")),
                "price": round(float(item["price"]), 2),
                "emoji": str(item.get("emoji", "🍽️")),
                "description": str(item.get("description", "")),
                "tags": list(item.get("tags", [])),
            }
        )
    return menu


def load_students() -> dict[str, dict[str, Any]]:
    raw = _read_json(BALANCE_FILE, [])
    students: dict[str, dict[str, Any]] = {}
    for entry in raw:
        email = str(entry.get("email", "")).strip().lower()
        if not email:
            continue
        daily = round(float(entry.get("daily_budget", DEFAULT_DAILY_BUDGET)), 2)
        weekly = round(float(entry.get("weekly_budget", daily * 5)), 2)
        low_alert = round(float(entry.get("low_balance_alert", DEFAULT_LOW_BALANCE_ALERT)), 2)
        students[email] = {
            "email": email,
            "name": str(entry.get("name", "")).strip(),
            "id": int(entry.get("id", 0)),
            "balance": round(float(entry.get("balance", 0.0)), 2),
            "daily_budget": daily,
            "weekly_budget": weekly,
            "low_balance_alert": low_alert,
        }
    return students


def save_students(students: dict[str, dict[str, Any]]) -> None:
    payload = [
        {
            "email": s["email"],
            "name": s["name"],
            "id": int(s["id"]),
            "balance": round(float(s["balance"]), 2),
            "daily_budget": round(float(s.get("daily_budget", DEFAULT_DAILY_BUDGET)), 2),
            "weekly_budget": round(float(s.get("weekly_budget", DEFAULT_WEEKLY_BUDGET)), 2),
            "low_balance_alert": round(
                float(s.get("low_balance_alert", DEFAULT_LOW_BALANCE_ALERT)), 2
            ),
        }
        for s in students.values()
    ]
    _write_json(BALANCE_FILE, payload)


def register_student(
    name: str,
    email: str,
    initial_balance: float = 50.00,
    daily_budget: float = DEFAULT_DAILY_BUDGET,
) -> tuple[bool, str, dict[str, Any] | None]:
    clean_name = name.strip()
    clean_email = email.strip().lower()
    if not clean_name or not clean_email or "@" not in clean_email:
        return False, "Please enter a valid name and email address.", None

    students = load_students()
    if clean_email in students:
        return False, "An account with this email already exists. Please sign in.", None

    next_id = max((s["id"] for s in students.values()), default=122) + 1
    new_student = {
        "email": clean_email,
        "name": clean_name,
        "id": next_id,
        "balance": round(max(0.0, float(initial_balance)), 2),
        "daily_budget": round(max(1.0, float(daily_budget)), 2),
        "weekly_budget": round(max(5.0, float(daily_budget) * 5), 2),
        "low_balance_alert": DEFAULT_LOW_BALANCE_ALERT,
    }
    students[clean_email] = new_student
    save_students(students)
    return True, f"Account created for {clean_name}!", new_student


def update_student_preferences(
    email: str,
    daily_budget: float,
    weekly_budget: float,
    low_balance_alert: float,
) -> dict[str, Any] | None:
    students = load_students()
    key = email.strip().lower()
    if key not in students:
        return None
    students[key]["daily_budget"] = round(max(1.0, float(daily_budget)), 2)
    students[key]["weekly_budget"] = round(max(1.0, float(weekly_budget)), 2)
    students[key]["low_balance_alert"] = round(max(0.5, float(low_balance_alert)), 2)
    save_students(students)
    return students[key]


def load_transactions(email: str) -> list[dict[str, Any]]:
    key = email.strip().lower()
    records: list[dict[str, Any]] = []

    food_raw = _read_json(FOOD_FILE, [])
    for idx, row in enumerate(food_raw):
        row_email = str(row.get("email", "")).strip().lower()
        if row_email != key:
            continue
        tx_type = str(row.get("type", "Purchase"))
        records.append(
            {
                "date": str(row.get("date", "")),
                "time": str(row.get("time", "12:00")),
                "item": str(row.get("food", "Unknown")),
                "category": str(row.get("category", "Other")),
                "quantity": int(row.get("quantity", 1)),
                "amount": round(float(row.get("total price", 0.0)), 2),
                "type": tx_type,
                "source": "food.json",
                "_order": idx,
            }
        )

    # Reverse food.json entries so newest appended purchases appear first
    records.reverse()

    if key == "eguo33@eastsideprep.org":
        elena_raw = _read_json(MEAL_BUDGET_FILE, [])
        for idx, row in enumerate(elena_raw):
            records.append(
                {
                    "date": str(row.get("Date", "")),
                    "time": "12:00",
                    "item": str(row.get("Item", "Lunch")),
                    "category": str(row.get("Meal", "Lunch")),
                    "quantity": 1,
                    "amount": round(float(row.get("Amount", 0.0)), 2),
                    "type": "Purchase",
                    "source": "meal_budget.json",
                    "_order": -(idx + 1),
                }
            )

    return records


def _today_match_strings() -> set[str]:
    now = datetime.now()
    day_no_zero = str(now.day)
    return {
        now.strftime("%Y-%m-%d"),
        now.strftime("%m-%d"),
        f"{day_no_zero}-{now.strftime('%b')}",
        now.strftime("%d-%b"),
    }


def get_today_spending(transactions: list[dict[str, Any]]) -> float:
    today_tokens = _today_match_strings()
    total = 0.0
    for tx in transactions:
        if tx.get("type", "Purchase") != "Purchase":
            continue
        if str(tx.get("date", "")).strip() in today_tokens:
            total += float(tx.get("amount", 0.0))
    return round(total, 2)


def record_purchase(
    email: str,
    student_name: str,
    cart: dict[str, int],
    menu_by_id: dict[str, dict[str, Any]],
) -> tuple[bool, str, float, list[dict[str, Any]]]:
    students = load_students()
    key = email.strip().lower()
    if key not in students:
        return False, "Student account not found.", 0.0, []

    line_items: list[dict[str, Any]] = []
    total_cost = 0.0
    for item_id, qty in cart.items():
        if qty <= 0 or item_id not in menu_by_id:
            continue
        item = menu_by_id[item_id]
        line_total = round(float(item["price"]) * int(qty), 2)
        total_cost = round(total_cost + line_total, 2)
        line_items.append(
            {
                "id": item_id,
                "name": item["name"],
                "emoji": item["emoji"],
                "category": item["category"],
                "quantity": int(qty),
                "unit_price": float(item["price"]),
                "line_total": line_total,
            }
        )

    if not line_items:
        return False, "Your cart is empty.", students[key]["balance"], []

    current_balance = float(students[key]["balance"])
    if total_cost > current_balance + 1e-9:
        shortfall = round(total_cost - current_balance, 2)
        return (
            False,
            f"Not enough funds! You need ${shortfall:.2f} more to complete this order.",
            current_balance,
            [],
        )

    new_balance = round(current_balance - total_cost, 2)
    students[key]["balance"] = new_balance
    save_students(students)

    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M")

    food_raw = _read_json(FOOD_FILE, [])
    for line in line_items:
        food_raw.append(
            {
                "name": student_name,
                "email": key,
                "food": line["name"],
                "quantity": line["quantity"],
                "total price": line["line_total"],
                "date": date_str,
                "time": time_str,
                "category": line["category"],
                "type": "Purchase",
            }
        )
    _write_json(FOOD_FILE, food_raw)

    return True, f"Order placed for ${total_cost:.2f}!", new_balance, line_items


def add_funds(email: str, student_name: str, amount: float) -> tuple[bool, str, float]:
    clean_amount = round(float(amount), 2)
    if clean_amount <= 0:
        return False, "Please enter an amount greater than $0.00.", 0.0

    students = load_students()
    key = email.strip().lower()
    if key not in students:
        return False, "Student account not found.", 0.0

    new_balance = round(float(students[key]["balance"]) + clean_amount, 2)
    students[key]["balance"] = new_balance
    save_students(students)

    now = datetime.now()
    food_raw = _read_json(FOOD_FILE, [])
    food_raw.append(
        {
            "name": student_name,
            "email": key,
            "food": f"Card Top-Up (+${clean_amount:.2f})",
            "quantity": 1,
            "total price": clean_amount,
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M"),
            "category": "Deposit",
            "type": "Deposit",
        }
    )
    _write_json(FOOD_FILE, food_raw)

    return True, f"Added ${clean_amount:.2f} to your lunch card!", new_balance


def get_affordable_items(
    menu: list[dict[str, Any]], max_budget: float
) -> list[dict[str, Any]]:
    cap = round(max(0.0, float(max_budget)), 2)
    affordable = [item for item in menu if float(item["price"]) <= cap + 1e-9]
    affordable.sort(key=lambda x: (-x["price"], x["name"]))
    return affordable


def get_smart_combos(
    menu: list[dict[str, Any]], max_budget: float
) -> list[dict[str, Any]]:
    cap = round(max(0.0, float(max_budget)), 2)
    if cap < 0.50:
        return []

    drinks = sorted(
        [m for m in menu if m["category"] == "Drinks"],
        key=lambda x: x["price"],
    )
    mains = sorted(
        [
            m
            for m in menu
            if m["category"] in ("Hot Meals & Sides", "Sandwiches & Wraps", "Breakfast")
        ],
        key=lambda x: -x["price"],
    )
    snacks = sorted(
        [m for m in menu if m["category"] == "Snacks"],
        key=lambda x: -x["price"],
    )
    treats = sorted(
        [m for m in menu if m["category"] == "Desserts & Treats"],
        key=lambda x: -x["price"],
    )

    combos: list[dict[str, Any]] = []

    def _best_pair(
        title: str,
        subtitle: str,
        primary_pool: list[dict[str, Any]],
        secondary_pool: list[dict[str, Any]],
    ) -> dict[str, Any] | None:
        best: tuple[float, dict[str, Any], dict[str, Any]] | None = None
        for p in primary_pool:
            for s in secondary_pool:
                total = round(p["price"] + s["price"], 2)
                if total <= cap + 1e-9:
                    if best is None or total > best[0]:
                        best = (total, p, s)
        if best is None:
            return None
        total, p, s = best
        return {
            "title": title,
            "subtitle": subtitle,
            "items": [p, s],
            "total": total,
            "leftover": round(cap - total, 2),
        }

    meal_combo = _best_pair(
        "Best Meal + Drink", "Most filling main paired with a drink", mains, drinks
    )
    if meal_combo:
        combos.append(meal_combo)

    snack_combo = _best_pair(
        "Snack + Drink Combo", "Quick energy boost within your limit", snacks, drinks
    )
    if snack_combo:
        combos.append(snack_combo)

    treat_combo = _best_pair(
        "Sweet Treat + Drink", "Dessert & beverage under budget", treats, drinks
    )
    if treat_combo:
        combos.append(treat_combo)

    return combos
