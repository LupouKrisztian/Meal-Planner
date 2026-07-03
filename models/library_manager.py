import json
import os
from . import recipe_manager

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
FILE = os.path.join(DATA_DIR, "libraries.json")

def get_default_library():
    return {"id": 1, "title": "My recipes", "recipe_ids": []}

def get_favorites_library():
    return {"id": 2, "title": "Favorites", "recipe_ids": []}

def load_libraries():
    if not os.path.exists(FILE):
        libraries = [get_default_library(), get_favorites_library()]
        save_libraries(libraries)
        return libraries

    try:
        with open(FILE, "r", encoding="utf-8") as f:
            libraries = json.load(f)
    except json.JSONDecodeError:
        libraries = []

    if not libraries:
        libraries = [get_default_library(), get_favorites_library()]
        save_libraries(libraries)
        return libraries

    if not any(lib["title"].strip().lower() == "my recipes" for lib in libraries):
        new_default = get_default_library()
        new_default["id"] = generate_library_id(libraries)
        libraries.insert(0, new_default)
        save_libraries(libraries)

    if not any(lib["title"].strip().lower() == "favorites" for lib in libraries):
        new_fav = get_favorites_library()
        new_fav["id"] = generate_library_id(libraries)
        libraries.append(new_fav)

    return libraries
    

def save_libraries(libraries):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(libraries, f, indent=4, ensure_ascii=False)


def generate_library_id(libraries):
    return max(lib["id"] for lib in libraries) + 1


def create_library(title):
    libraries = load_libraries()
  
    if any(lib["title"].strip().lower() == title.strip().lower() for lib in libraries):
        print("Library already exists!")
        return
    
    new_lib = {
        "id": generate_library_id(libraries),
        "title": title,
        "recipe_ids": []
    }

    libraries.append(new_lib)
    save_libraries(libraries)
    print(f"Library '{title}' created!")


def add_recipe_to_library(recipe_id, library_id=None):
    libraries = load_libraries()

    if library_id is None:
        library = libraries[0]
    else:
        library = next((lib for lib in libraries if lib["id"] == library_id), None)
        if library is None:
            print("Library not found. Adding to default library.")
            library = libraries[0]

    if recipe_id not in library["recipe_ids"]:
        library["recipe_ids"].append(recipe_id)
        save_libraries(libraries)
        print(f"Recipe added to library '{library['title']}'")
    else:
        print("Recipe already in this library!")


def remove_recipe_from_library(recipe_id, library_id):
    libraries = load_libraries()

    library = next((lib for lib in libraries if lib["id"] == library_id), None)
    if not library:
        print("Library not found.")
        return
    
    if recipe_id not in library["recipe_ids"]:
        print("Recipe not in this library.")
        return
    
    library["recipe_ids"].remove(recipe_id)

    if library_id == 1:
        for lib in libraries:
            if recipe_id in lib["recipe_ids"]:
                lib["recipe_ids"].remove(recipe_id)

        save_libraries(libraries)

        recipe_manager.delete_recipe(recipe_id)
        print("Recipe deleted completely (removed from My recipes).")
        return
    
    still_used = any(
        recipe_id in lib["recipe_ids"]
        for lib in libraries
        if lib["id"] != library_id
    )

    save_libraries(libraries)

    if not still_used:
        recipe_manager.delete_recipe(recipe_id)
        print("Recipe removed from library and deleted (no longer used).")
    else:
        print(f"Recipe removed from library '{library['title']}'")


def delete_library(library_id):
    libraries = load_libraries()

    if library_id == 1:
        print("Cannot delete default library 'My recipes'.")
        return

    library = next((lib for lib in libraries if lib["id"] == library_id), None)
    if not library:
        print("Library not found.")
        return

    libraries = [lib for lib in libraries if lib["id"] != library_id]

    save_libraries(libraries)
    print(f"Library '{library['title']}' deleted.")