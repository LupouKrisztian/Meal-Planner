import tkinter as tk
import os
from tkinter import ttk
from controllers import recipe_controller, library_controller
from utils import text_parser
from utils.tooltip import ToolTip

def load_icon(name):
    base = os.path.dirname(__file__)
    return tk.PhotoImage(file=os.path.join(base, "..", "assets", name))

def create_scrollable_frame(parent):
    bg_color = "#dcdad5"

    canvas = tk.Canvas(parent, bg=bg_color, highlightthickness=0)
    scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)

    scrollable_frame = ttk.Frame(canvas)

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")

    canvas.configure(yscrollcommand=scrollbar.set)

    def update_scrollregion(event=None):
        canvas.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))

        if scrollable_frame.winfo_height() <= canvas.winfo_height():
            scrollbar.pack_forget()
        else:
            scrollbar.pack(side="right", fill="y")

    scrollable_frame.bind("<Configure>", update_scrollregion)

    def _on_mousewheel(event):
        if scrollable_frame.winfo_height() > canvas.winfo_height():
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", _on_mousewheel))
    canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))

    canvas.pack(side="left", fill="both", expand=True)
    update_scrollregion()

    return scrollable_frame

def refresh_recipe_details(frame, rid):
    recipe = recipe_controller.get_recipe_by_id(rid)
    if not recipe:
        return

    for widget in frame.winfo_children():
        widget.destroy()

    ttk.Label(frame, text="Ingredients:", font=("Segoe UI", 12, "underline")).pack(anchor="w", pady=(5,0))
    for ing in recipe["ingredients"]:
        line = " ".join(filter(None, [ing["quantity"], ing["unit"], ing["item"]]))
        ttk.Label(frame, text=f"- {line}", font=("Segoe UI", 10)).pack(anchor="w")

    ttk.Label(frame, text="Steps:", font=("Segoe UI", 12, "underline")).pack(anchor="w", pady=(5,0))
    for i, step in enumerate(recipe["steps"], 1):
        ttk.Label(frame, text=f"{i}. {step}", font=("Segoe UI", 10)).pack(anchor="w")

def toggle_cooked(rid, content_frame, button):
    current = recipe_controller.get_cooked(rid)
    recipe_controller.set_cooked(rid, not current)
    button.config(bg="#fff176" if not current else "#dcdad5")
    refresh_recipe_details(content_frame, rid)

def rate_recipe(rid, content_frame, value, like_btn, dislike_btn):
    current = recipe_controller.get_liked(rid)
    new_value = None if current == value else value
    recipe_controller.set_liked(rid, new_value)

    if new_value is True:
        library_controller.add_to_favorites(rid)
    else:
        library_controller.remove_from_favorites(rid)

    if new_value is True:
        like_btn.config(bg="#c3ffb9")
        dislike_btn.config(bg="#dcdad5")
    elif new_value is False:
        like_btn.config(bg="#dcdad5")
        dislike_btn.config(bg="#ffa1a1")
    else:
        like_btn.config(bg="#dcdad5")
        dislike_btn.config(bg="#dcdad5")

    refresh_recipe_details(content_frame, rid)

def add_to_library(rid, selected_lib, lib_map):
    name = selected_lib.get()
    if not name or name not in lib_map:
        return

    lib_id_selected = lib_map[name]
    library_controller.add_recipe_to_library(rid, lib_id_selected)

def open_add_to_library_popup(rid, parent):
    win = tk.Toplevel(parent)
    win.title("Add Recipe to Library")
    win.geometry("400x200")
    frame = ttk.Frame(win, padding=10)
    frame.pack(fill="both", expand=True)

    ttk.Label(frame, text="Select a library to add this recipe:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0,5))

    user_libraries = library_controller.get_available_libraries_for_recipe(rid)
    lib_names = [lib["title"] for lib in user_libraries]
    lib_map = {lib["title"]: lib["id"] for lib in user_libraries}

    selected_lib = tk.StringVar()
    combo = ttk.Combobox(frame, textvariable=selected_lib, values=lib_names, state="readonly")
    combo.pack(fill="x", pady=5)
    if lib_names:
        combo.current(0)
    else:
        combo["values"] = ["No libraries available"]
        combo.current(0)
        combo.config(state="disabled")

    def add_to_selected_library():
        name = selected_lib.get()
        if name and name in lib_map:
            library_controller.add_recipe_to_library(rid, lib_map[name])
        win.destroy()

    ttk.Button(frame, text="Add", command=add_to_selected_library).pack(pady=10)

def update_recipe(rid, parent_tab, content_frame):
    recipe = recipe_controller.get_recipe_by_id(rid)
    if not recipe:
        return

    win = tk.Toplevel(parent_tab.frame)
    win.title(f"Update Recipe: {recipe['title']}")
    win.geometry("600x500")

    frame = ttk.Frame(win, padding=10)
    frame.pack(fill="both", expand=True)

    ttk.Label(frame, text="Edit full recipe text:", font=("Segoe UI", 10, "bold")).pack(anchor="w")

    full_text = text_parser.recombine_elements(recipe)

    text_box = tk.Text(frame, height=20)
    text_box.pack(fill="both", expand=True, pady=10)
    text_box.insert("1.0", full_text)

    def save_update():
        new_text = text_box.get("1.0", tk.END).strip()
        if not new_text:
            win.destroy()
            return

        recipe_controller.update_recipe_from_text(rid, new_text)
        refresh_recipe_details(content_frame, rid)

        if hasattr(parent_tab, "recipe_title_label"):
            recipe = recipe_controller.get_recipe_by_id(rid)
            parent_tab.recipe_title_label.config(text=recipe["title"])

        if hasattr(parent_tab, "refresh_recipes"):
            parent_tab.refresh_recipes()
        win.destroy()

    ttk.Button(frame, text="Save Changes", command=save_update).pack(pady=5)

def show_recipe_view(frame, rid, parent_tab, library_id=None):
    if parent_tab.list_frame:
        parent_tab.list_frame.pack_forget()

    if hasattr(parent_tab, "top_bar"):
        parent_tab.top_bar.pack_forget()

    if parent_tab.detail_frame:
        parent_tab.detail_frame.destroy()

    parent_tab.detail_frame = ttk.Frame(parent_tab.frame)
    parent_tab.detail_frame.pack(fill="both", expand=True)

    top_bar = ttk.Frame(parent_tab.detail_frame)
    top_bar.pack(fill="x")

    like_img = load_icon("like.png")
    dislike_img = load_icon("dislike.png")
    cooked_img = load_icon("pan.png")
    add_img = load_icon("add.png")
    update_img = load_icon("update.png")
    back_img = load_icon("back.png")

    parent_tab.recipe_like_img = like_img
    parent_tab.recipe_dislike_img = dislike_img
    parent_tab.recipe_cooked_img = cooked_img
    parent_tab.recipe_add_img = add_img
    parent_tab.recipe_update_img = update_img
    parent_tab.recipe_back_img = back_img

    back_btn = tk.Button(
        top_bar,
        image=back_img,
        bd=0,
        relief="flat",
        highlightthickness=0,
        bg="#dcdad5",
        command=lambda: parent_tab.show_library_view(library_id)
        if library_id else parent_tab.show_list()
    )
    back_btn.pack(side="left", padx=5, pady=5)

    recipe = recipe_controller.get_recipe_by_id(rid)
    if recipe:
        parent_tab.recipe_title_label = tk.Label(
            top_bar,
            text=recipe["title"],
            font=("Segoe UI", 16, "bold"),
            bg="#dcdad5"
        )
        parent_tab.recipe_title_label.pack(side="left", padx=(10,0))

    scroll_container = ttk.Frame(parent_tab.detail_frame)
    scroll_container.pack(fill="both", expand=True)

    content_frame = create_scrollable_frame(scroll_container)

    refresh_recipe_details(content_frame, rid)

    liked_state = recipe_controller.get_liked(rid)

    action_frame = tk.Frame(parent_tab.detail_frame, bg="#dcdad5")
    action_frame.pack(fill="x", pady=10, padx=5) 

    like_btn = tk.Button(
        action_frame,
        image=like_img,
        bd=0,
        relief="flat",
        highlightthickness=0,
        bg="#c3ffb9" if liked_state is True else "#dcdad5",
        command=lambda: rate_recipe(rid, content_frame, True, like_btn, dislike_btn)
    )
    like_btn.pack(side="left", padx=(0,10))

    dislike_btn = tk.Button(
        action_frame,
        image=dislike_img,
        bd=0,
        relief="flat",
        highlightthickness=0,
        bg="#ffa1a1" if liked_state is False else "#dcdad5",
        command=lambda: rate_recipe(rid, content_frame, False, like_btn, dislike_btn)
    )
    dislike_btn.pack(side="left", padx=(0,10))

    cooked_btn = tk.Button(
        action_frame,
        image=cooked_img,
        bd=0,
        relief="flat",
        highlightthickness=0,
        bg="#fff176" if recipe_controller.get_cooked(rid) else "#dcdad5",
        command=lambda: toggle_cooked(rid, content_frame, cooked_btn)
    )
    cooked_btn.pack(side="left", padx=(0,10))

    add_btn = tk.Button(
        action_frame,
        image=add_img,
        bd=0,
        relief="flat",
        highlightthickness=0,
        bg="#dcdad5",
        command=lambda: open_add_to_library_popup(rid, parent_tab.frame)
    )
    add_btn.pack(side="left", padx=(0,10))

    update_btn = tk.Button(
        action_frame,
        image=update_img,
        bd=0,
        relief="flat",
        highlightthickness=0,
        bg="#dcdad5",
        command=lambda: update_recipe(rid, parent_tab, content_frame)
    )
    update_btn.pack(side="left", padx=(0, 10))

    ToolTip(like_btn, "Like this recipe")
    ToolTip(dislike_btn, "Dislike this recipe")
    ToolTip(cooked_btn, "Mark as cooked")
    ToolTip(add_btn, "Add recipe to a library")
    ToolTip(update_btn, "Edit this recipe")
    ToolTip(back_btn, "Go back")