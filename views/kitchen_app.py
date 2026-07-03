from tkinter import ttk
from views.my_recipes_tab import MyRecipesTab
from views.libraries_tab import LibrariesTab

class KitchenApp:
    def __init__(self, root):
        self.root = root
        root.title("Daiana's Kitchen")
        root.geometry("800x600")
        ttk.Style().theme_use("clam")

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True)

        self.my_recipes_tab = MyRecipesTab(self.notebook)
        self.libraries_tab = LibrariesTab(self.notebook)