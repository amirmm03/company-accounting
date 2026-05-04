import tkinter as tk
from tkinter import messagebox


# --- Custom Dialogs ---
class AddCompanyDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.transient(parent)
        self.grab_set()
        self.title("افزودن شرکت جدید")

        self.company_name = None
        self.company_area = None
        self.company_street = None
        self.company_owner = None
        self.company_coefficient = None
        self.company_page = None
        self.billing_period_months = None

        parent.update_idletasks()
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()

        tk.Label(self, text="نام شرکت:").grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.name_entry = tk.Entry(self)
        self.name_entry.grid(row=0, column=1, padx=5, pady=5, sticky='ew')

        tk.Label(self, text="متراژ (عدد):").grid(row=1, column=0, padx=5, pady=5, sticky='w')
        self.area_entry = tk.Entry(self)
        self.area_entry.grid(row=1, column=1, padx=5, pady=5, sticky='ew')

        tk.Label(self, text="نام خیابان:").grid(row=2, column=0, padx=5, pady=5, sticky='w')
        self.street_entry = tk.Entry(self)
        self.street_entry.grid(row=2, column=1, padx=5, pady=5, sticky='ew')

        tk.Label(self, text="نام مالک:").grid(row=3, column=0, padx=5, pady=5, sticky='w')
        self.owner_entry = tk.Entry(self)
        self.owner_entry.grid(row=3, column=1, padx=5, pady=5, sticky='ew')

        tk.Label(self, text="ضریب شارژ (عدد):").grid(row=4, column=0, padx=5, pady=5, sticky='w')
        self.coefficient_entry = tk.Entry(self)
        self.coefficient_entry.grid(row=4, column=1, padx=5, pady=5, sticky='ew')
        self.coefficient_entry.insert(0, "1.0")  # Set a default value

        tk.Label(self, text="صفحه دفتر:").grid(row=5, column=0, padx=5, pady=5, sticky='w')
        self.page_entry = tk.Entry(self)
        self.page_entry.grid(row=5, column=1, padx=5, pady=5, sticky='ew')

        tk.Label(self, text="دوره صورتحساب (ماه):").grid(row=6, column=0, padx=5, pady=5, sticky='w')
        self.billing_period_entry = tk.Entry(self)
        self.billing_period_entry.grid(row=6, column=1, padx=5, pady=5, sticky='ew')
        self.billing_period_entry.insert(0, "2")  # default = 2

        button_frame = tk.Frame(self)
        button_frame.grid(row=7, column=0, columnspan=2, pady=10)

        tk.Button(button_frame, text="افزودن", command=self.on_add).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="لغو", command=self.on_cancel).pack(side=tk.RIGHT, padx=5)

        self.protocol("WM_DELETE_WINDOW", self.on_cancel)
        self.name_entry.focus_set()

        self.update_idletasks()
        dialog_width = self.winfo_width()
        dialog_height = self.winfo_height()

        x = parent_x + (parent_width // 2) - (dialog_width // 2)
        y = parent_y + (parent_height // 2) - (dialog_height // 2)

        self.geometry(f"+{x}+{y}")
        self.wait_window(self)

    def on_add(self):
        name = self.name_entry.get().strip()
        area_str = self.area_entry.get().strip()
        street_name = self.street_entry.get().strip()
        owner_name = self.owner_entry.get().strip()
        coefficient_str = self.coefficient_entry.get().strip()
        page = self.page_entry.get().strip()
        billing_period_str = self.billing_period_entry.get().strip()

        if not name:
            messagebox.showerror("خطای ورودی", "نام شرکت نمی‌تواند خالی باشد.", parent=self)
            return
        try:
            area = float(area_str)
            if area <= 0:
                messagebox.showerror("خطای ورودی", "متراژ باید یک عدد مثبت باشد.", parent=self)
                return
        except ValueError:
            messagebox.showerror("خطای ورودی", "متراژ باید یک عدد معتبر باشد.", parent=self)
            return
        if not owner_name:
            messagebox.showerror("خطای ورودی", "نام مالک نمی‌تواند خالی باشد.", parent=self)
            return
        try:
            coefficient = float(coefficient_str)
            if coefficient <= 0:
                messagebox.showerror("خطای ورودی", "ضریب شارژ باید یک عدد مثبت باشد.", parent=self)
                return
        except ValueError:
            messagebox.showerror("خطای ورودی", "ضریب شارژ باید یک عدد معتبر باشد.", parent=self)
            return
        try:
            page = int(page)
        except ValueError:
            messagebox.showerror("خطای ورودی", "صفحه باید یک عدد معتبر باشد.", parent=self)
            return
        
        try:
            billing_period = int(billing_period_str)
            if billing_period <= 0:
                messagebox.showerror("خطای ورودی", "دوره باید یک عدد صحیح مثبت باشد.", parent=self)
                return
        except ValueError:
            messagebox.showerror("خطای ورودی", "دوره باید یک عدد صحیح معتبر باشد.", parent=self)
            return

        self.company_name = name
        self.company_area = area
        self.company_street = street_name
        self.company_owner = owner_name
        self.company_coefficient = coefficient
        self.company_page = page
        self.billing_period_months = billing_period
        self.destroy()

    def on_cancel(self):
        self.company_name = None
        self.company_area = None
        self.company_street = None
        self.company_owner = None
        self.company_coefficient = None
        self.company_page = None
        self.billing_period_months = None
        self.destroy()


# --- Custom Dialogs ---
class EditCompanyDialog(tk.Toplevel):
    def __init__(self, parent, company):
        super().__init__(parent)
        self.transient(parent)
        self.grab_set()
        self.title("ویرایش شرکت")

        self.company_name = company.name
        self.company_area = company.area
        self.company_street = company.street_name
        self.company_owner = company.owner_name
        self.company_coefficient = company.charging_coefficient
        self.company_page = company.page
        self.billing_period_months = company.billing_period_months

        current_bill = company.get_current_bill()
        self.previous_dept = current_bill['previous_dept'] if current_bill else 0.0
        self.penalty_amount = current_bill['penalty_amount'] if current_bill else 0.0

        parent.update_idletasks()
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()

        tk.Label(self, text="نام شرکت:").grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.name_entry = tk.Entry(self)
        self.name_entry.grid(row=0, column=1, padx=5, pady=5, sticky='ew')
        self.name_entry.insert(0, self.company_name)

        tk.Label(self, text="متراژ (عدد):").grid(row=1, column=0, padx=5, pady=5, sticky='w')
        self.area_entry = tk.Entry(self)
        self.area_entry.grid(row=1, column=1, padx=5, pady=5, sticky='ew')
        self.area_entry.insert(0, str(self.company_area))

        tk.Label(self, text="نام خیابان:").grid(row=2, column=0, padx=5, pady=5, sticky='w')
        self.street_entry = tk.Entry(self)
        self.street_entry.grid(row=2, column=1, padx=5, pady=5, sticky='ew')
        self.street_entry.insert(0, self.company_street)

        tk.Label(self, text="نام مالک:").grid(row=3, column=0, padx=5, pady=5, sticky='w')
        self.owner_entry = tk.Entry(self)
        self.owner_entry.grid(row=3, column=1, padx=5, pady=5, sticky='ew')
        self.owner_entry.insert(0, self.company_owner)

        tk.Label(self, text="ضریب شارژ (عدد):").grid(row=4, column=0, padx=5, pady=5, sticky='w')
        self.coefficient_entry = tk.Entry(self)
        self.coefficient_entry.grid(row=4, column=1, padx=5, pady=5, sticky='ew')
        self.coefficient_entry.insert(0, str(self.company_coefficient))

        tk.Label(self, text="صفحه دفتر:").grid(row=5, column=0, padx=5, pady=5, sticky='w')
        self.page_entry = tk.Entry(self)
        self.page_entry.grid(row=5, column=1, padx=5, pady=5, sticky='ew')
        self.page_entry.insert(0, self.company_page)

        tk.Label(self, text="دوره صورتحساب (ماه):").grid(row=6, column=0, padx=5, pady=5, sticky='w')
        self.billing_period_entry = tk.Entry(self)
        self.billing_period_entry.grid(row=6, column=1, padx=5, pady=5, sticky='ew')
        self.billing_period_entry.insert(0, str(self.billing_period_months))

        tk.Label(self, text="بدهی معوقه:").grid(row=7, column=0, padx=5, pady=5, sticky='w')
        self.previous_dept_entry = tk.Entry(self)
        self.previous_dept_entry.grid(row=7, column=1, padx=5, pady=5, sticky='ew')
        self.previous_dept_entry.insert(0, str(self.previous_dept))

        tk.Label(self, text="مبلغ جریمه:").grid(row=8, column=0, padx=5, pady=5, sticky='w')
        self.penalty_entry = tk.Entry(self)
        self.penalty_entry.grid(row=8, column=1, padx=5, pady=5, sticky='ew')
        self.penalty_entry.insert(0, str(self.penalty_amount))

        button_frame = tk.Frame(self)
        button_frame.grid(row=9, column=0, columnspan=2, pady=10)

        tk.Button(button_frame, text="ذخیره", command=self.on_save).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="لغو", command=self.on_cancel).pack(side=tk.RIGHT, padx=5)

        self.protocol("WM_DELETE_WINDOW", self.on_cancel)
        self.name_entry.focus_set()

        self.update_idletasks()
        dialog_width = self.winfo_width()
        dialog_height = self.winfo_height()

        x = parent_x + (parent_width // 2) - (dialog_width // 2)
        y = parent_y + (parent_height // 2) - (dialog_height // 2)

        self.geometry(f"+{x}+{y}")
        self.wait_window(self)

    def on_save(self):

        name = self.name_entry.get().strip()
        area_str = self.area_entry.get().strip()
        street_name = self.street_entry.get().strip()
        owner_name = self.owner_entry.get().strip()
        coefficient_str = self.coefficient_entry.get().strip()
        previous_dept_str = self.previous_dept_entry.get().strip()
        page = self.page_entry.get().strip()
        billing_period_str = self.billing_period_entry.get().strip()
        penalty_str = self.penalty_entry.get().strip()

        if not name:
            messagebox.showerror("خطای ورودی", "نام شرکت نمی‌تواند خالی باشد.", parent=self)
            return

        if not owner_name:
            messagebox.showerror("خطای ورودی", "نام مالک نمی‌تواند خالی باشد.", parent=self)
            return

        if not street_name:
            messagebox.showerror("خطای ورودی", "خیابان نمی‌تواند خالی باشد.", parent=self)
            return

        try:
            area = float(area_str)
            coefficient = float(coefficient_str)
            previous_dept = float(previous_dept_str)
            penalty = float(penalty_str)

            if area <= 0:
                messagebox.showerror("خطای ورودی", "متراژ باید یک عدد مثبت باشد.", parent=self)
                return
            if coefficient <= 0:
                messagebox.showerror("خطای ورودی", "ضریب شارژ باید یک عدد مثبت باشد.", parent=self)
                return
            if penalty < 0 or previous_dept < 0:
                messagebox.showerror("خطای ورودی", "جریمه و بدهی باید یک عدد نامنفی باشد.", parent=self)
                return


        except ValueError:
            messagebox.showerror("خطای ورودی", "متراژ و ضریب شارژ و جریمه باید اعداد معتبر باشند.", parent=self)
            return
        try:
            page = int(page)
        except ValueError:
            messagebox.showerror("خطای ورودی", "صفحه باید یک عدد معتبر باشد.", parent=self)
            return
        try:
            billing_period = int(billing_period_str)
            if billing_period <= 0:
                messagebox.showerror(
                    "خطای ورودی",
                    "دوره صورتحساب باید یک عدد صحیح مثبت باشد.",
                    parent=self
                )
                return
        except ValueError:
            messagebox.showerror(
                "خطای ورودی",
                "دوره صورتحساب باید یک عدد صحیح معتبر باشد.",
                parent=self
            )
            return

        self.company_name = name
        self.company_area = area
        self.company_street = street_name
        self.company_owner = owner_name
        self.company_coefficient = coefficient
        self.company_page = page
        self.previous_dept = previous_dept
        self.billing_period_months = billing_period
        self.penalty_amount = penalty
        self.destroy()

    def on_cancel(self):
        self.company_name = None
        self.company_area = None
        self.company_street = None
        self.company_owner = None
        self.company_page = None
        self.company_coefficient = None
        self.billing_period_months = None
        self.penalty_amount = None
        self.destroy()


class PaymentDialog(tk.Toplevel):
    def __init__(self, parent, remaining_balance):
        super().__init__(parent)
        self.transient(parent)
        self.grab_set()
        self.title("پرداخت مبلغ")

        self.payment_amount = None
        self.remaining_balance = remaining_balance

        parent.update_idletasks()
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()

        tk.Label(self, text=f"مانده حساب: {self.remaining_balance:.2f}").pack(pady=5)
        tk.Label(self, text="مبلغ پرداختی:").pack(pady=5)
        self.amount_entry = tk.Entry(self)
        self.amount_entry.pack(padx=5, pady=5)
        self.amount_entry.insert(0, f"{self.remaining_balance:.2f}")

        button_frame = tk.Frame(self)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="پرداخت", command=self.on_pay).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="لغو", command=self.on_cancel).pack(side=tk.RIGHT, padx=5)

        self.protocol("WM_DELETE_WINDOW", self.on_cancel)
        self.amount_entry.focus_set()

        self.update_idletasks()
        dialog_width = self.winfo_width()
        dialog_height = self.winfo_height()

        x = parent_x + (parent_width // 2) - (dialog_width // 2)
        y = parent_y + (parent_height // 2) - (dialog_height // 2)

        self.geometry(f"+{x}+{y}")
        self.wait_window(self)

    def on_pay(self):
        amount_str = self.amount_entry.get().strip()
        try:
            amount = float(amount_str)
            if amount <= 0:
                messagebox.showerror("خطای ورودی", "مبلغ پرداختی باید یک عدد مثبت باشد.", parent=self)
                return
            if amount > self.remaining_balance and self.remaining_balance > 0:
                confirm_overpayment = messagebox.askyesno(
                    "تایید پرداخت",
                    "آیا می‌خواهید با مبلغی بیشتر از مانده حساب پرداخت را ادامه دهید؟",
                    parent=self
                )
                if not confirm_overpayment:
                    return
        except ValueError:
            messagebox.showerror("خطای ورودی", "مبلغ پرداختی باید یک عدد معتبر باشد.", parent=self)
            return

        self.payment_amount = amount
        self.destroy()

    def on_cancel(self):
        self.payment_amount = None
        self.destroy()
