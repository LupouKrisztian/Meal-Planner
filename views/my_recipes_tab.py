import tkinter as tk
import os
from tkinter import ttk
from controllers import recipe_controller, library_controller
from views.recipe_view import show_recipe_view
from utils.tooltip import ToolTip


class MyRecipesTab:
    def load_icon(self, name):
        base = os.path.dirname(__file__)
        return tk.PhotoImage(file=os.path.join(base, "..", "assets", name))
    
    def __init__(self, parent):
        self.frame = ttk.Frame(parent, padding=10)
        parent.add(self.frame, text="My Recipes")

        self.top_bar = ttk.Frame(self.frame)
        self.top_bar.pack(fill="x")

        self.add_img = self.load_icon("add1.png")
        self.delete_img = self.load_icon("delete.png")

        self.delete_btn = tk.Button(
            self.top_bar,
            image=self.delete_img,
            bd=0,
            relief="flat",
            highlightthickness=0,
            bg="#dcdad5",
            command=self.remove_selected_recipe
        )
        self.delete_btn.pack(side="right", padx=5, pady=5)

        self.add_btn = tk.Button(
            self.top_bar,
            image=self.add_img,
            bd=0,
            relief="flat",
            highlightthickness=0,
            bg="#dcdad5",
            command=self.add_recipe
        )
        self.add_btn.pack(side="right", padx=5, pady=5)

        ToolTip(self.add_btn, "Create recipe")
        ToolTip(self.delete_btn, "Delete selected recipe")

        self.list_frame = ttk.Frame(self.frame)
        self.list_frame.pack(fill="both", expand=True)

        list_container = ttk.Frame(self.list_frame)
        list_container.pack(fill="both", expand=True, pady=10)

        scrollbar = ttk.Scrollbar(list_container, orient="vertical")
        self.recipe_listbox = tk.Listbox(list_container, yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.recipe_listbox.yview)

        self.recipe_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.recipe_listbox.bind(
            "<Enter>",
            lambda e: self.recipe_listbox.bind_all(
                "<MouseWheel>",
                lambda ev: self.recipe_listbox.yview_scroll(int(-1*(ev.delta/120)), "units")
            )
        )
        self.recipe_listbox.bind("<Leave>", lambda e: self.recipe_listbox.unbind_all("<MouseWheel>"))

        self.recipe_listbox.bind("<Double-Button-1>", self.on_double_click)

        self.recipe_ids = []
        self.detail_frame = None

        self.refresh_recipes()

    def on_double_click(self, event):
        self.open_selected_recipe()

    def get_default_library(self):
        libraries = library_controller.get_libraries()
        return next((l for l in libraries if l["title"].strip().lower() == "my recipes"), None)

    def refresh_recipes(self):
        self.recipe_listbox.delete(0, tk.END)
        self.recipe_ids = []

        default_lib = self.get_default_library()
        if not default_lib:
            return

        for r in recipe_controller.get_recipes_by_ids(default_lib["recipe_ids"]):
            self.recipe_listbox.insert(tk.END, r['title'])
            self.recipe_ids.append(r['id'])

    def open_selected_recipe(self):
        selection = self.recipe_listbox.curselection()
        if selection:
            rid = self.recipe_ids[selection[0]]
            show_recipe_view(self.frame, rid, parent_tab=self)

    def remove_selected_recipe(self):
        selection = self.recipe_listbox.curselection()
        if selection:
            rid = self.recipe_ids[selection[0]]
            library_controller.remove_recipe(rid, 1)
            self.refresh_recipes()

    def show_list(self):
        if self.detail_frame:
            self.detail_frame.destroy()
            self.detail_frame = None

        self.top_bar.pack(fill="x")
        self.list_frame.pack(fill="both", expand=True)

    def add_recipe(self):
        win = tk.Toplevel(self.frame)
        win.title("Add Recipe")
        win.geometry("600x500")

        frame = ttk.Frame(win, padding=10)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Paste full recipe:", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        text_box = tk.Text(frame, height=15)
        text_box.pack(fill="both", expand=True, pady=10)

        def save():
            full_text = text_box.get("1.0", tk.END).strip()
            if full_text:
                recipe_controller.create_recipe_from_text(full_text)
                self.refresh_recipes()
            win.destroy()

        ttk.Button(frame, text="Save Recipe", command=save).pack(pady=5)