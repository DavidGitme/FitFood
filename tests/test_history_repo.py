import pytest

from nutrition.calculator import calculate_nutrition, calculate_totals, load_food_db
from nutrition.evaluator import evaluate_healthy_plate
from storage.history_repo import (build_meal_record, clear_history, delete_meal, get_all_meals,
                                  init_db, save_meal)

DB = load_food_db()


@pytest.fixture
def db_path(tmp_path):
    path = tmp_path / "test_history.db"
    init_db(path)
    return path


def make_record(foods):
    items, _ = calculate_nutrition(foods, DB)
    return build_meal_record("Déficit calórico", items, calculate_totals(items), evaluate_healthy_plate(items))


def test_save_and_read(db_path):
    meal_id = save_meal(make_record([("rice", 100), ("chicken", 100)]), db_path)
    meals = get_all_meals(db_path)
    assert len(meals) == 1
    assert meals[0].id == meal_id
    assert meals[0].profile == "Déficit calórico"
    assert meals[0].total_calories == 295


def test_delete_meal(db_path):
    first = save_meal(make_record([("rice", 100)]), db_path)
    save_meal(make_record([("egg", 50)]), db_path)
    delete_meal(first, db_path)
    assert [m.id for m in get_all_meals(db_path)] != [first]
    assert len(get_all_meals(db_path)) == 1


def test_clear_history(db_path):
    save_meal(make_record([("rice", 100)]), db_path)
    clear_history(db_path)
    assert get_all_meals(db_path) == []


def test_empty_meal_is_not_saved(db_path):
    with pytest.raises(ValueError):
        save_meal(make_record([]), db_path)
    assert get_all_meals(db_path) == []


def test_sql_injection_is_stored_as_text(db_path):
    record = make_record([("rice", 100)])
    record.profile = "x'); DROP TABLE meals; --"
    save_meal(record, db_path)
    assert get_all_meals(db_path)[0].profile == record.profile


def test_no_images_in_folder(db_path):
    save_meal(make_record([("rice", 100)]), db_path)
    files = [p.suffix for p in db_path.parent.iterdir()]
    assert not {".jpg", ".jpeg", ".png"} & set(files)
