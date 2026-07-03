import tkinter as tk
from views.kitchen_app import KitchenApp  

def run():
    root = tk.Tk()
    KitchenApp(root)
    root.mainloop()

if __name__ == "__main__":
    run()