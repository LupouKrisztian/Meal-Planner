import tkinter as tk
import os
from tkinter import ttk
from controllers import library_controller, recipe_controller
from views.recipe_view import show_recipe_view
from utils.tooltip import ToolTip

class LibrariesTab:
    def __init__(self, parent):
        self.frame = ttk.Frame(parent, padding=10)
        parent.add(self.frame, text="Libraries")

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
            command=self.delete_library
        )
        self.delete_btn.pack(side="right", padx=5, pady=5)

        self.add_btn = tk.Button(
            self.top_bar,
            image=self.add_img,
            bd=0,
            relief="flat",
            highlightthickness=0,
            bg="#dcdad5",
            command=self.create_library
        )
        self.add_btn.pack(side="right", padx=5, pady=5)

        ToolTip(self.add_btn, "Create library")
        ToolTip(self.delete_btn, "Delete selected library") 

        self.list_frame = ttk.Frame(self.frame)
        self.list_frame.pack(fill="both", expand=True)

        list_container = ttk.Frame(self.list_frame)
        list_container.pack(fill="both", expand=True, pady=10)

        scrollbar = ttk.Scrollbar(list_container, orient="vertical")
        self.library_listbox = tk.Listbox(list_container, yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.library_listbox.yview)

        self.library_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.library_listbox.bind(
            "<Enter>",
            lambda e: self.library_listbox.bind_all(
                "<MouseWheel>",
                lambda ev: self.library_listbox.yview_scroll(int(-1*(ev.delta/120)), "units")
            )
        )
        self.library_listbox.bind("<Leave>", lambda e: self.library_listbox.unbind_all("<MouseWheel>"))

        self.library_listbox.bind("<Double-Button-1>", self.on_double_click)

        self.library_ids = []
        self.current_recipe_ids = []
        self.detail_frame = None
        self.current_library_id = None
        self.refresh_libraries()

    def on_double_click(self, event):
        self.open_selected_library()

    def refresh_libraries(self):
        self.library_listbox.delete(0, tk.END)
        self.library_ids = []

        for lib in library_controller.get_libraries():
            if lib["title"].strip().lower() == "my recipes":
                continue
            self.library_listbox.insert(tk.END, lib['title'])
            self.library_ids.append(lib['id'])

    def open_selected_library(self):
        selection = self.library_listbox.curselection()
        if selection:
            lib_id = self.library_ids[selection[0]]
            self.show_library_view(lib_id)

    def create_library(self):
        win = tk.Toplevel(self.frame)
        win.title("Create Library")
        win.geometry("400x200")

        frame = ttk.Frame(win, padding=10)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Library name:").pack(pady=5)
        entry = ttk.Entry(frame)
        entry.pack(fill="x", pady=5)

        def save():
            title = entry.get().strip()
            if title:
                library_controller.create_library(title)
                self.refresh_libraries()
            win.destroy()

        ttk.Button(frame, text="Create", command=save).pack(pady=10)

    def delete_library(self):
        selection = self.library_listbox.curselection()
        if selection:
            lib_id = self.library_ids[selection[0]]
            library_controller.delete_library(lib_id)
            self.refresh_libraries()

    def show_list(self):
        self.current_library_id = None

        if self.detail_frame:
            self.detail_frame.destroy()
            self.detail_frame = None

        self.top_bar.pack(fill="x")
        self.list_frame.pack(fill="both", expand=True)

    def remove_recipe_from_list(self, listbox, lib_id):
        selection = listbox.curselection()
        if not selection:
            return

        rid = self.current_recipe_ids[selection[0]]
        library_controller.remove_recipe(rid, lib_id)
        self.show_library_view(lib_id)

    def open_recipe_from_list(self, listbox, lib_id):
        selection = listbox.curselection()
        if selection:
            rid = self.current_recipe_ids[selection[0]]
            show_recipe_view(
                self.detail_frame,
                rid,
                parent_tab=self,
                library_id=lib_id
            )

    def load_icon(self, name):
        base = os.path.dirname(__file__)
        return tk.PhotoImage(file=os.path.join(base, "..", "assets", name))
    
    def show_library_view(self, lib_id):
        self.current_library_id = lib_id

        self.list_frame.pack_forget()
        self.top_bar.pack_forget()
        if self.detail_frame:
            self.detail_frame.destroy()

        self.detail_frame = ttk.Frame(self.frame)
        self.detail_frame.pack(fill="both", expand=True)

        top_bar = ttk.Frame(self.detail_frame)
        top_bar.pack(fill="x")

        self.back_img = self.load_icon("back.png")

        back_btn = tk.Button(
            top_bar,
            image=self.back_img,
            bd=0,
            relief="flat",
            highlightthickness=0,
            bg="#dcdad5",
            command=self.show_list
        )
        back_btn.pack(side="left", padx=5, pady=5)
        ToolTip(back_btn, "Go back")

        remove_btn = tk.Button(
            top_bar,
            image=self.delete_img,
            bd=0,
            relief="flat",
            highlightthickness=0,
            bg="#dcdad5",
            command=lambda: self.remove_recipe_from_list(recipe_listbox, lib_id)
        )
        remove_btn.pack(side="right", padx=5, pady=5)
        ToolTip(remove_btn, "Remove selected recipe")

        lib = next((l for l in library_controller.get_libraries() if l["id"] == lib_id), None)
        if not lib:
            return

        title_label = tk.Label(
            top_bar,
            text=lib['title'],
            font=("Segoe UI", 16, "bold"),
            bg="#dcdad5"
        )
        title_label.pack(side="left", padx=(10,0))

        container = ttk.Frame(self.detail_frame)
        container.pack(fill="both", expand=True, pady=10)

        scrollbar = ttk.Scrollbar(container, orient="vertical")
        recipe_listbox = tk.Listbox(container, yscrollcommand=scrollbar.set)
        scrollbar.config(command=recipe_listbox.yview)

        recipe_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        recipe_listbox.bind(
            "<Enter>",
            lambda e: recipe_listbox.bind_all(
                "<MouseWheel>",
                lambda ev: recipe_listbox.yview_scroll(int(-1*(ev.delta/120)), "units")
            )
        )
        recipe_listbox.bind(
            "<Leave>",
            lambda e: recipe_listbox.unbind_all("<MouseWheel>")
        )

        recipe_listbox.bind(
            "<Double-Button-1>",
            lambda e: self.open_recipe_from_list(recipe_listbox, lib_id)
        )

        self.current_recipe_ids = []
        recipes = recipe_controller.get_recipes_by_ids(lib["recipe_ids"])

        for r in recipes:
            recipe_listbox.insert(tk.END, r['title'])
            self.current_recipe_ids.append(r['id'])