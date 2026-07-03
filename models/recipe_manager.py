import json
import os
import hashlib

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
FILE = os.path.join(DATA_DIR, "recipes.json")

def load_recipes():
    if not os.path.exists(FILE):
        return []

    try:
        with open(FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return []
    
    f.close()

def save_recipes(data):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False) 
    
    f.close()
    
def generate_id(recipes):
    if not recipes:
        return 1
    return max(r["id"] for r in recipes) + 1

def recipe_hash(recipe):
    ingredients = sorted([f"{ing['quantity']} {ing['unit']} {ing['item']}".strip() for ing in recipe["ingredients"]])
    steps = recipe["steps"]

    full_text = recipe["title"].strip().lower() + "\n" + "\n".join(ingredients) + "\n" + "\n".join(steps)
    
    return hashlib.md5(full_text.encode("utf-8")).hexdigest()

def save_recipe(recipe):
    data = load_recipes()
    
    new_hash = recipe_hash(recipe)

    if any(recipe_hash(r) == new_hash for r in data):
        print("Recipe already exists!")
        return
    
    recipe["id"] = generate_id(data)
    data.append(recipe)
    save_recipes(data)

    print("Recipe saved!")

    return recipe["id"]

def delete_recipe(recipe_id):
    data = load_recipes()

    new_data = [r for r in data if r["id"] != recipe_id]

    if len(new_data) == len(data):
        print("Recipe not found.")
        return

    save_recipes(new_data)
    print("Recipe deleted!")

def set_liked(recipe_id, value):
    data = load_recipes()
    for r in data:
        if r["id"] == recipe_id:
            r["liked"] = value
            save_recipes(data)
            print("Recipe rating updated!")
            return
    print("Recipe not found.")

def get_liked(recipe_id):
    data = load_recipes()
    recipe = next((r for r in data if r["id"] == recipe_id), None)
    if recipe:
        return recipe["liked"]
    print("Recipe not found.")

def set_cooked(recipe_id, value):
    data = load_recipes()
    for r in data:
        if r["id"] == recipe_id:
            r["cooked"] = value
            save_recipes(data)
            print("Recipe cooking status updated!")
            return
    print("Recipe not found.")

def get_cooked(recipe_id):
    data = load_recipes()
    recipe = next((r for r in data if r["id"] == recipe_id), None)
    if recipe:
        return recipe["cooked"]
    print("Recipe not found.")

def update_recipe(recipe):
    data = load_recipes()
    for i, r in enumerate(data):
        if r["id"] == recipe["id"]:
            data[i] = recipe
            save_recipes(data)
            print("Recipe updated!")
            return
    print("Recipe not found, cannot update.")