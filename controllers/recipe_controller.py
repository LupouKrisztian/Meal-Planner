from models import recipe_manager, library_manager
from utils import text_parser

def create_recipe_from_text(input_text):
    title, text_without_title = text_parser.extract_title_and_text(input_text)
    ingredients_text, steps_text = text_parser.split_sections(text_without_title)

    raw_ingredients = text_parser.split_ingredients(ingredients_text)
    ingredients = [text_parser.parse_ingredient(i) for i in raw_ingredients]

    steps = text_parser.parse_steps(steps_text)

    recipe = {
        "id": None,
        "title": title,
        "cooked": False,
        "liked": None,
        "ingredients": ingredients,
        "steps": steps
    }

    recipe_id = recipe_manager.save_recipe(recipe)

    if recipe_id:
        libraries = library_manager.load_libraries()
        library_manager.add_recipe_to_library(recipe_id, libraries[0]["id"])

def update_recipe_from_text(rid, input_text):
    title, text_without_title = text_parser.extract_title_and_text(input_text)
    ingredients_text, steps_text = text_parser.split_sections(text_without_title)

    raw_ingredients = text_parser.split_ingredients(ingredients_text)
    ingredients = [text_parser.parse_ingredient(i) for i in raw_ingredients]

    steps = text_parser.parse_steps(steps_text)

    recipe = {
        "id": rid,  
        "title": title,
        "cooked": get_cooked(rid),  
        "liked": get_liked(rid),    
        "ingredients": ingredients,
        "steps": steps
    }

    recipe_manager.update_recipe(recipe)

def get_all_recipes():
    return recipe_manager.load_recipes()

def get_recipes_by_ids(ids):
    recipes = recipe_manager.load_recipes()
    return [r for r in recipes if r["id"] in ids]

def get_recipe_by_id(rid):
    recipes = recipe_manager.load_recipes()
    return next((r for r in recipes if r["id"] == rid), None)

def set_cooked(recipe_id, value):
    recipe_manager.set_cooked(recipe_id, value)

def set_liked(recipe_id, value):
    recipe_manager.set_liked(recipe_id, value)

def get_cooked(recipe_id):
    return recipe_manager.get_cooked(recipe_id)

def get_liked(recipe_id):
    return recipe_manager.get_liked(recipe_id)