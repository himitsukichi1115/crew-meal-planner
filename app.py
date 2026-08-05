import math

from flask import Flask, render_template, request


app = Flask(__name__)

MAX_PEOPLE = 10_000
MAX_AMOUNT_GRAMS = 1_000_000


DEFAULT_VALUES = {
    "regular_people": "10",
    "large_people": "5",
    "rice_regular": "200",
    "rice_large": "300",
    "rice_unit": "1000",
    "meat_regular": "150",
    "meat_large": "250",
    "meat_unit": "500",
    "vegetables_regular": "100",
    "vegetables_large": "150",
    "vegetables_unit": "300",
}

INGREDIENTS = (
    ("rice", "米", "袋"),
    ("meat", "肉", "パック"),
    ("vegetables", "野菜", "パック"),
)


def parse_non_negative_integer(form, field_name, label, errors, maximum=MAX_PEOPLE):
    """入力値を0以上の整数として検証して返す。"""
    raw_value = form.get(field_name, "").strip()
    if raw_value == "":
        errors.append(f"{label}を入力してください。")
        return None

    try:
        value = int(raw_value)
    except ValueError:
        errors.append(f"{label}は0以上の整数で入力してください。")
        return None

    if value < 0:
        errors.append(f"{label}に負の数は入力できません。")
        return None
    if value > maximum:
        errors.append(f"{label}は{maximum:,}以下で入力してください。")
        return None
    return value


def parse_positive_number(form, field_name, label, errors, maximum=MAX_AMOUNT_GRAMS):
    """入力値を0より大きい数として検証して返す。"""
    raw_value = form.get(field_name, "").strip()
    if raw_value == "":
        errors.append(f"{label}を入力してください。")
        return None

    try:
        value = float(raw_value)
    except ValueError:
        errors.append(f"{label}は0より大きい数で入力してください。")
        return None

    if not math.isfinite(value) or value <= 0:
        errors.append(f"{label}は0より大きい数で入力してください。")
        return None
    if value > maximum:
        errors.append(f"{label}は{maximum:,}g以下で入力してください。")
        return None
    return value


def calculate_ingredient(regular_people, large_people, regular_amount, large_amount, purchase_unit):
    """食材の必要量、購入数、余りを計算する。"""
    total_amount = regular_people * regular_amount + large_people * large_amount
    purchase_count = math.ceil(total_amount / purchase_unit)
    leftover_amount = purchase_count * purchase_unit - total_amount
    return total_amount, purchase_count, leftover_amount


def display_number(value):
    """整数値は小数点なし、それ以外は読みやすい形式にする。"""
    return f"{value:g}"


@app.route("/", methods=["GET", "POST"])
def index():
    values = DEFAULT_VALUES.copy()
    errors = []
    results = []

    if request.method == "POST":
        values.update({key: request.form.get(key, "") for key in DEFAULT_VALUES})

        regular_people = parse_non_negative_integer(request.form, "regular_people", "普通盛りの人数", errors)
        large_people = parse_non_negative_integer(request.form, "large_people", "大盛りの人数", errors)

        parsed_ingredients = []
        for key, name, purchase_label in INGREDIENTS:
            regular_amount = parse_positive_number(request.form, f"{key}_regular", f"{name}の普通盛り基準量", errors)
            large_amount = parse_positive_number(request.form, f"{key}_large", f"{name}の大盛り基準量", errors)
            purchase_unit = parse_positive_number(request.form, f"{key}_unit", f"{name}の購入単位", errors)
            parsed_ingredients.append((name, purchase_label, regular_amount, large_amount, purchase_unit))

        if not errors:
            for name, purchase_label, regular_amount, large_amount, purchase_unit in parsed_ingredients:
                total, count, leftover = calculate_ingredient(
                    regular_people, large_people, regular_amount, large_amount, purchase_unit
                )
                results.append({
                    "name": name,
                    "total": display_number(total),
                    "count": count,
                    "purchase_label": purchase_label,
                    "leftover": display_number(leftover),
                })

    return render_template("index.html", values=values, errors=errors, results=results)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
