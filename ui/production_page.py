# ui/production_page.py
import customtkinter as ctk
from tkinter import ttk, messagebox
import db.queries as q
from models.session import Session


class AssignWorkerForm(ctk.CTkToplevel):
    def __init__(self, master, task_id, refresh_callback):
        super().__init__(master)
        self.title("Призначення виконавця")
        self.geometry("400x200")
        self.refresh_callback = refresh_callback
        self.task_id = task_id
        self.grab_set()

        self.workers = q.get_all_workers()
        worker_names = [f"{w['id']} - {w['повне_імя']} ({w['посада']})" for w in self.workers]

        ctk.CTkLabel(self, text="Оберіть працівника:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 10))

        self.worker_var = ctk.StringVar(value=worker_names[0] if worker_names else "Немає працівників")
        self.cb_workers = ctk.CTkComboBox(self, values=worker_names, variable=self.worker_var, width=300)
        self.cb_workers.pack(pady=10)

        ctk.CTkButton(self, text="Призначити", command=self.assign).pack(pady=20)

    def assign(self):
        worker_str = self.worker_var.get()
        if " - " in worker_str:
            worker_id = int(worker_str.split(" - ")[0])
            q.update_task_worker(self.task_id, worker_id)
            self.refresh_callback()  # Миттєве оновлення таблиці (Для T6.5)
            self.destroy()


class ChangeStatusForm(ctk.CTkToplevel):
    def __init__(self, master, task_id, current_worker, refresh_callback):
        super().__init__(master)
        self.title("Зміна статусу")
        self.geometry("300x200")
        self.refresh_callback = refresh_callback
        self.task_id = task_id
        self.current_worker = current_worker
        self.grab_set()

        ctk.CTkLabel(self, text="Новий статус:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 10))

        statuses = ["В роботі", "Виконано", "Призупинено"]
        self.status_var = ctk.StringVar(value=statuses[0])
        ctk.CTkComboBox(self, values=statuses, variable=self.status_var, width=200).pack(pady=10)

        ctk.CTkButton(self, text="Зберегти", fg_color="green", hover_color="darkgreen", command=self.save_status).pack(
            pady=20)

    def save_status(self):
        new_status = self.status_var.get()

        # Блокування завершення без виконавця (Для T6.4)
        if new_status == "Виконано" and self.current_worker == "Не призначено":
            messagebox.showwarning("Увага", "Призначте виконавця перед завершенням!")
            return

        q.update_task_status(self.task_id, new_status)
        self.refresh_callback()
        self.destroy()


class ProductionPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")

        # Отримуємо поточного користувача з сесії
        self.user = Session.current_user

        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", padx=20, pady=20)

        ctk.CTkLabel(top_frame, text="Фільтр за статусом:").pack(side="left", padx=(0, 10))
        self.filter_var = ctk.StringVar(value="Всі")
        self.filter_cb = ctk.CTkComboBox(
            top_frame,
            values=["Всі", "Нове", "В роботі", "Виконано", "Призупинено"],
            variable=self.filter_var,
            command=self.load_data
        )
        self.filter_cb.pack(side="left")

        ctk.CTkButton(top_frame, text="Призначити виконавця", command=self.open_assign_form).pack(side="right", padx=5)
        ctk.CTkButton(top_frame, text="Змінити статус", fg_color="green", hover_color="darkgreen",
                      command=self.open_status_form).pack(side="right", padx=5)

        style = ttk.Style()
        style.configure("Treeview", rowheight=35, font=("Arial", 12))
        style.configure("Treeview.Heading", font=("Arial", 13, "bold"), padding=(0, 5))

        columns = ("id", "order_id", "client", "worker", "status", "plan_date", "fact_date")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=15)
        self.tree.heading("id", text="№")
        self.tree.heading("order_id", text="Замовлення")
        self.tree.heading("client", text="Клієнт")
        self.tree.heading("worker", text="Виконавець")
        self.tree.heading("status", text="Статус")
        self.tree.heading("plan_date", text="План. дата")
        self.tree.heading("fact_date", text="Факт. дата")

        self.tree.column("id", width=50, anchor="center")
        self.tree.column("order_id", width=100, anchor="center")
        self.tree.column("client", width=200)
        self.tree.column("worker", width=200)
        self.tree.column("status", width=120, anchor="center")
        self.tree.column("plan_date", width=120, anchor="center")
        self.tree.column("fact_date", width=120, anchor="center")

        self.tree.pack(fill="both", expand=True, padx=20, pady=10)
        self.load_data()

    def load_data(self, *args):
        for item in self.tree.get_children():
            self.tree.delete(item)

        tasks = q.get_production_tasks(self.filter_var.get())
        for t in tasks:
            # Фільтрація для Майстра (Для T6.1)
            if self.user and self.user['посада'] == "Майстер виробництва":
                # Ховаємо завдання інших працівників (але показуємо "Не призначено", щоб майстер міг їх взяти)
                if t['працівник'] != self.user['повне_імя'] and t['працівник'] != "Не призначено":
                    continue
                # За замовчуванням ховаємо завершені завдання, щоб не заважали
                if self.filter_var.get() == "Всі" and t['статус'] == "Виконано":
                    continue

            fact_date = t['фактична_дата'] if t['фактична_дата'] else "—"
            self.tree.insert("", "end", values=(
                t['id'], f"№ {t['order_id']}", t['клієнт'],
                t['працівник'], t['статус'], t['планова_дата'], fact_date
            ))

    def get_selected_task_id(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Увага", "Оберіть завдання зі списку!")
            return None
        return selected

    def open_assign_form(self):
        selected = self.get_selected_task_id()
        if selected:
            task_id = self.tree.item(selected[0])['values'][0]
            AssignWorkerForm(self, task_id, self.load_data)

    def open_status_form(self):
        selected = self.get_selected_task_id()
        if selected:
            task_id = self.tree.item(selected[0])['values'][0]
            current_worker = self.tree.item(selected[0])['values'][3]
            ChangeStatusForm(self, task_id, current_worker, self.load_data)