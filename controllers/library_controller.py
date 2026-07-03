from models import library_manager


def get_libraries():
    return library_manager.load_libraries()


def get_available_libraries_for_recipe(recipe_id):
    libraries = library_manager.load_libraries()

    return [
        lib for lib in libraries
        if lib["title"].strip().lower() not in ["my recipes", "favorites"]
        and recipe_id not in lib["recipe_ids"]
    ]


def create_library(title):
    library_manager.create_library(title)


def delete_library(lib_id):
    library_manager.delete_library(lib_id)


def add_recipe_to_library(recipe_id, library_id):
    library_manager.add_recipe_to_library(recipe_id, library_id)


def remove_recipe(recipe_id, lib_id):
    library_manager.remove_recipe_from_library(recipe_id, lib_id)


def add_to_favorites(recipe_id):
    library_manager.add_recipe_to_library(recipe_id, 2)


def remove_from_favorites(recipe_id):
    library_manager.remove_recipe_from_library(recipe_id, 2)