from app.calculations import calculate_cost, calculate_nutrients


def test_calculate_nutrients_for_150_grams():
    assert calculate_nutrients(100, 10, 5, 20, 150) == (150, 15, 7.5, 30)


def test_calculate_cost_for_part_of_package():
    assert calculate_cost(200, 500, 100) == 40


def test_calculate_cost_for_full_package():
    assert calculate_cost(150, 500, 500) == 150
