# ui/dictionaries_page.py
import customtkinter as ctk
from tkinter import ttk, messagebox
import db.queries as q


class MaterialForm(ctk.CTkToplevel):
    def __init__(self, master, refresh_callback, material_id=None):
        super().__init__(master)
        self.title("Дані матеріалу")
        self.geometry("300x350")
        self.refresh_callback = refresh_callback
        self.material_id = material_id
        self.grab_set()

        self.name_entry = ctk.CTkEntry(self, placeholder_text="Назва матеріалу")
        self.name_entry.pack(pady=10, padx=20, fill="x")

        self.price_entry = ctk.CTkEntry(self, placeholder_text="Ціна за кг")
        self.price_entry.pack(pady=10, padx=20, fill="x")

        self.stock_entry = ctk.CTkEntry(self, placeholder_text="Залишок (кг)")
        self.stock_entry.pack(pady=10, padx=20, fill="x")

        ctk.CTkButton(self, text="Зберегти", command=self.save_material).pack(pady=20)

        if self.material_id:
            m = q.select_by_id("МАТЕРІАЛ", self.material_id)
            if m:
                self.name_entry.insert(0, m['назва'])
                self.price_entry.insert(0, str(m['ціна_за_кг']))
                self.stock_entry.insert(0, str(m['залишок_кг']))

    def save_material(self):
        name = self.name_entry.get().strip()
        price = float(self.price_entry.get() or 0)
        stock = float(self.stock_entry.get() or 0)

        if name:
            if self.material_id:
                q.update_record("МАТЕРІАЛ", self.material_id, назва=name, ціна_за_кг=price, залишок_кг=stock)
            else:
                q.insert_record("МАТЕРІАЛ", назва=name, ціна_за_кг=price, залишок_кг=stock)
            self.refresh_callback()
            self.destroy()


class DictionariesPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")

        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=20)

        self.tab_types = self.tabview.add("Типи конструкцій")
        self.tab_materials = self.tabview.add("Матеріали")

        self.setup_types_tab()
        self.setup_materials_tab()

    def setup_types_tab(self):
        self.tree_types = ttk.Treeview(self.tab_types, columns=("id", "name", "price"), show="headings", height=15)
        self.tree_types.heading("id", text="ID")
        self.tree_types.heading("name", text="Назва")
        self.tree_types.heading("price", text="Ціна за кг (грн)")
        self.tree_types.pack(fill="both", expand=True, pady=10)
        self.load_types()

    def setup_materials_tab(self):
        btn_frame = ctk.CTkFrame(self.tab_materials, fg_color="transparent")
        btn_frame.pack(fill="x", pady=5)

        ctk.CTkButton(btn_frame, text="Додати", command=lambda: MaterialForm(self, self.load_materials)).pack(
            side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Редагувати", command=self.edit_material).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Видалити", fg_color="red", command=self.delete_material).pack(side="left",
                                                                                                     padx=5)

        self.tree_materials = ttk.Treeview(self.tab_materials, columns=("id", "name", "price", "stock"),
                                           show="headings", height=15)
        self.tree_materials.heading("id", text="ID")
        self.tree_materials.heading("name", text="Назва матеріалу")
        self.tree_materials.heading("price", text="Ціна за кг")
        self.tree_materials.heading("stock", text="Залишок (кг)")
        self.tree_materials.pack(fill="both", expand=True, pady=10)
        self.tree_materials.bind("<Double-1>", lambda e: self.edit_material())
        self.load_materials()

    def load_types(self):
        for item in self.tree_types.get_children(): self.tree_types.delete(item)
        for t in q.select_all("ТИП_КОНСТРУКЦІЇ"):
            self.tree_types.insert("", "end", values=(t['id'], t['назва'], t['ціна_за_кг']))

    def load_materials(self):
        for item in self.tree_materials.get_children(): self.tree_materials.delete(item)
        for m in q.select_all("МАТЕРІАЛ"):
            self.tree_materials.insert("", "end", values=(m['id'], m['назва'], m['ціна_за_кг'], m['залишок_кг']))

    def edit_material(self):
        selected = self.tree_materials.selection()
        if selected:
            m_id = self.tree_materials.item(selected[0])['values'][0]
            MaterialForm(self, self.load_materials, m_id)

    def delete_material(self):
        selected = self.tree_materials.selection()
        if selected:
            m_id = self.tree_materials.item(selected[0])['values'][0]
            q.delete_record("МАТЕРІАЛ", m_id)
            self.load_materials()