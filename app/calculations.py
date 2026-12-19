def calculate_nutrients(calories, proteins, fats, carbs, portion_weight):
    return (
        calories * (portion_weight / 100),
        proteins * (portion_weight / 100),
        fats * (portion_weight / 100),
        carbs * (portion_weight / 100),
    )


def calculate_cost(cost, package_weight, consumed_amount):
    return cost * (consumed_amount / package_weight)


def calculate_daily_totals(entries):
    totals = {
        "calories": 0.0,
        "proteins": 0.0,
        "fats": 0.0,
        "carbs": 0.0,
        "cost": 0.0,
    }

    for entry in entries:
        calories, proteins, fats, carbs = calculate_nutrients(
            entry.product.calories,
            entry.product.proteins,
            entry.product.fats,
            entry.product.carbs,
            entry.weight,
        )
        totals["calories"] += calories
        totals["proteins"] += proteins
        totals["fats"] += fats
        totals["carbs"] += carbs
        totals["cost"] += calculate_cost(
            entry.product.package_price,
            entry.product.package_weight,
            entry.weight,
        )

    return {key: round(value, 2) for key, value in totals.items()}
