import tkinter as tk
from tkinter import messagebox, filedialog

from csv_utils import export_companies_to_csv, import_companies_from_csv
from model import Company
from pdf import get_resource_path, generate_pdf_bill_all
from utils import load_companies, save_companies, get_current_persian_period, load_settings, save_settings_file
from company_dialogs import AddCompanyDialog, EditCompanyDialog, PaymentDialog
from template_dialogs import EditPdfTemplatesDialog

# --- GUI Application ---
class CompanyBillingApp:
    def __init__(self, master):
        self.master = master
        master.title("سیستم صورتحساب شرکت‌ها")
        master.geometry("1000x700")

        self.cost_per_unit_area, self.profit = load_settings()
        self.companies = load_companies()
        self.selected_company = None

        # --- Frames ---
        self.config_frame = tk.LabelFrame(master, text="تنظیمات", padx=10, pady=10)
        self.config_frame.pack(fill=tk.X, padx=10, pady=10)

        main_frame = tk.Frame(master)
        main_frame.pack(fill=tk.BOTH, expand=True)

        self.company_frame = tk.LabelFrame(main_frame, text="شرکت‌ها", padx=10, pady=10)
        self.company_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.details_frame = tk.LabelFrame(main_frame, text="جزئیات شرکت و صورتحساب‌ها", padx=10, pady=10)
        self.details_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        # --- Configuration Settings ---
        tk.Label(self.config_frame, text="هزینه بر متر مربع:").grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.cost_per_unit_entry = tk.Entry(self.config_frame)
        self.cost_per_unit_entry.grid(row=0, column=1, padx=5, pady=5, sticky='ew')
        self.cost_per_unit_entry.insert(0, str(self.cost_per_unit_area))

        tk.Label(self.config_frame, text="کسر جریمه (مثلاً یک درصد 0.01):").grid(row=0, column=2, padx=5, pady=5,
                                                                                 sticky='w')
        self.profit_entry = tk.Entry(self.config_frame)
        self.profit_entry.grid(row=0, column=3, padx=5, pady=5, sticky='ew')
        self.profit_entry.insert(0, str(self.profit))

        save_settings_button = tk.Button(self.config_frame, text="ذخیره تنظیمات", command=self.save_settings)
        save_settings_button.grid(row=0, column=4, padx=5, pady=5, sticky='ew')

        export_csv_button = tk.Button(self.config_frame, text="خروجی CSV", command=self.export_to_csv)
        export_csv_button.grid(row=1, column=0, padx=5, pady=5, sticky='ew', columnspan=2)

        import_csv_button = tk.Button(self.config_frame, text="ورودی CSV", command=self.import_from_csv)
        import_csv_button.grid(row=1, column=2, padx=5, pady=5, sticky='ew', columnspan=2)

        edit_pdf_text_button = tk.Button(self.config_frame, text="ویرایش قالب PDF", command=self.open_pdf_templates_dialog)
        edit_pdf_text_button.grid(row=1, column=4, padx=5, pady=5, sticky='ew')

        self.config_frame.columnconfigure(1, weight=1)
        self.config_frame.columnconfigure(3, weight=1)

        # --- Company List ---
        self.company_list_label = tk.Label(self.company_frame, text="یک یا چند شرکت را انتخاب کنید")
        self.company_list_label.pack(pady=5)

        self.company_listbox = tk.Listbox(
            self.company_frame,
            height=15,
            selectmode=tk.EXTENDED   # <-- allow multi-select (Ctrl / Shift)
        )
        self.company_listbox.pack(fill=tk.BOTH, expand=True)
        self.company_listbox.bind('<<ListboxSelect>>', self.on_company_select)

        # --- Company Buttons ---
        self.add_company_button = tk.Button(self.company_frame, text="افزودن شرکت", command=self.add_company)
        self.add_company_button.pack(pady=5, fill=tk.X)

        self.edit_company_button = tk.Button(self.company_frame, text="ویرایش شرکت", command=self.edit_company)
        self.edit_company_button.pack(pady=5, fill=tk.X)
        self.edit_company_button.config(state=tk.DISABLED)

        self.remove_company_button = tk.Button(self.company_frame, text="حذف شرکت انتخاب شده",
                                               command=self.remove_company)
        self.remove_company_button.pack(pady=5, fill=tk.X)

        self.issue_all_bills_button = tk.Button(self.company_frame, text="صدور صورتحساب ماهانه برای همه",
                                                command=self.issue_monthly_bills_for_all)
        self.issue_all_bills_button.pack(pady=5, fill=tk.X)

        self.generate_all_bills_pdf_button = tk.Button(self.company_frame, text="صورتحساب فعال برای همه pdf تولید",
                                                       command=self.generate_all_bills_pdf)
        self.generate_all_bills_pdf_button.pack(pady=5, fill=tk.X)

        # --- Company Details & Bills ---
        self.company_name_label = tk.Label(self.details_frame, text="نام: ")
        self.company_name_label.pack(anchor='e', pady=2)

        self.owner_label = tk.Label(self.details_frame, text="نام مالک: ")
        self.owner_label.pack(anchor='e', pady=2)

        self.coefficient_label = tk.Label(self.details_frame, text="ضریب شارژ: ")
        self.coefficient_label.pack(anchor='e', pady=2)

        self.company_area_label = tk.Label(self.details_frame, text="متراژ: ")
        self.company_area_label.pack(anchor='e', pady=2)

        self.company_street_label = tk.Label(self.details_frame, text="نام خیابان: ")
        self.company_street_label.pack(anchor='e', pady=2)

        self.company_period_label = tk.Label(self.details_frame, text="تعداد ماه هر صورتحساب: ")
        self.company_period_label.pack(anchor='e', pady=2)

        self.company_page_label = tk.Label(self.details_frame, text="صفحه دفتر: ")
        self.company_page_label.pack(anchor='e', pady=2)

        # New section for editing
        self.edit_frame = tk.LabelFrame(self.details_frame, text="ویرایش", padx=10, pady=10)
        self.edit_frame.pack(fill=tk.X, pady=5)

        self.bill_list_label = tk.Label(self.details_frame, text="صورتحساب فعال")
        self.bill_list_label.pack(anchor='e', pady=5)

        self.bill_listbox = tk.Listbox(self.details_frame, height=1)
        self.bill_listbox.pack(fill=tk.BOTH, expand=True)

        self.make_payment_button = tk.Button(self.details_frame, text="پرداخت مبلغ",
                                             command=self.make_payment)
        self.make_payment_button.pack(pady=5, fill=tk.X)
        self.make_payment_button.config(state=tk.DISABLED)

        self.generate_pdf_button = tk.Button(self.details_frame, text="صورتحساب فعال pdf تولید",
                                             command=self.generate_pdf_for_active_bill)
        self.generate_pdf_button.pack(pady=5, fill=tk.X)
        self.generate_pdf_button.config(state=tk.DISABLED)

        self.refresh_company_list()

    def save_settings(self):
        """Saves configuration settings to a JSON file."""
        try:
            new_cost = float(self.cost_per_unit_entry.get())
            new_profit = float(self.profit_entry.get())

            if new_cost <= 0 or new_profit < 0:
                messagebox.showerror("خطای ورودی", "مقادیر باید مثبت باشند.")
                return

            save_settings_file(new_cost, new_profit)
            self.cost_per_unit_area = new_cost
            self.profit = new_profit
            messagebox.showinfo("موفقیت", "تنظیمات با موفقیت ذخیره شد.")

        except ValueError:
            messagebox.showerror("خطای ورودی", "لطفاً مقادیر عددی معتبر وارد کنید.")

    def edit_company(self):
        if not self.selected_company:
            messagebox.showwarning("انتخابی صورت نگرفته", "لطفاً یک شرکت را برای ویرایش انتخاب کنید.")
            return

        # Instantiate the new dialog class with the selected company
        dialog = EditCompanyDialog(self.master, self.selected_company)

        # After the dialog is closed, check the values
        new_name = dialog.company_name
        new_area = dialog.company_area
        new_street = dialog.company_street
        new_owner = dialog.company_owner
        new_coefficient = dialog.company_coefficient
        new_previous_dept = dialog.previous_dept
        new_page = dialog.company_page
        new_period = dialog.billing_period_months
        new_penalty = dialog.penalty_amount

        if new_name is None:  # User canceled
            return

        # Check for duplicate name if the name was changed
        if new_name != self.selected_company.name and any(c.name == new_name for c in self.companies):
            messagebox.showerror("خطا", "شرکتی با این نام از قبل وجود دارد.")
            return

        # Update the company object
        self.selected_company.name = new_name
        self.selected_company.area = new_area
        self.selected_company.street_name = new_street
        self.selected_company.owner_name = new_owner
        self.selected_company.charging_coefficient = new_coefficient
        self.selected_company.page = new_page
        self.selected_company.billing_period_months = new_period


        current_bill = self.selected_company.get_current_bill()
        if current_bill:
            current_bill['previous_dept'] = new_previous_dept
            if new_penalty != current_bill['penalty_amount']:
                current_bill['penalty_amount'] = new_penalty
            else:
                current_bill['penalty_amount'] = current_bill['previous_dept'] * self.profit

            # Recalculate total amount and update paid status
            new_total = current_bill['base_bill_amount'] + current_bill['penalty_amount'] + current_bill['previous_dept']
            current_bill['total_bill_amount'] = new_total

            # Check if the total paid exceeds the new total and adjust
            if current_bill['paid_amount'] >= new_total:
                current_bill['paid_amount'] = new_total
                current_bill['is_paid_in_full'] = True
            else:
                current_bill['is_paid_in_full'] = False

        # Save changes and refresh the GUI
        self.refresh_company_list()
        messagebox.showinfo("موفقیت", "اطلاعات شرکت با موفقیت به روز شد.")

    def refresh_company_list(self):
        """Populates the company listbox with current companies, preserving selection."""
        current_selected_company_name = self.selected_company.name if self.selected_company else None
        self.company_listbox.unbind('<<ListboxSelect>>')

        self.company_listbox.delete(0, tk.END)
        for company in self.companies:
            self.company_listbox.insert(tk.END, company.name)

        self.company_listbox.bind('<<ListboxSelect>>', self.on_company_select)

        if current_selected_company_name:
            for i, company in enumerate(self.companies):
                if company.name == current_selected_company_name:
                    self.company_listbox.selection_set(i)
                    self.company_listbox.activate(i)
                    self.on_company_select(None)
                    break
        else:
            self.clear_details()

        save_companies(self.companies)

    def on_company_select(self, event):
        """Handles selection of a company from the listbox."""
        if self.master.focus_get() != self.company_listbox:
            return
        selected_indices = self.company_listbox.curselection()

        if not selected_indices:
            self.selected_company = None
            self.clear_details()
            self.make_payment_button.config(state=tk.DISABLED)
            self.generate_pdf_button.config(state=tk.DISABLED)
            self.edit_company_button.config(state=tk.DISABLED)
            return

        index = selected_indices[0]
        self.selected_company = self.companies[index]
        self.edit_company_button.config(state=tk.NORMAL)
        self.display_company_details()

    def clear_details(self):
        """Clears the company details and bill list."""
        self.company_name_label.config(text="نام: ")
        self.company_area_label.config(text="متراژ: ")
        self.company_street_label.config(text="نام خیابان: ")
        self.company_period_label.config(text="تعداد ماه هر صورتحساب: ")
        self.company_page_label.config(text="صفحه دفتر: ")
        self.bill_listbox.delete(0, tk.END)
        self.make_payment_button.config(state=tk.DISABLED)
        self.generate_pdf_button.config(state=tk.DISABLED)
        self.edit_company_button.config(state=tk.DISABLED)

    def display_company_details(self):
        """Displays details and the active bill for the selected company."""
        if not self.selected_company:
            self.clear_details()
            return

        self.company_name_label.config(text=f"نام: {self.selected_company.name}")
        self.owner_label.config(text=f"نام مالک: {self.selected_company.owner_name}")
        self.coefficient_label.config(text=f"ضریب شارژ: {self.selected_company.charging_coefficient}")
        self.company_area_label.config(text=f"متراژ: {self.selected_company.area:.2f} متر مربع")
        self.company_street_label.config(text=f"نام خیابان: {self.selected_company.street_name}")
        self.company_period_label.config(text=f"تعداد ماه هر صورتحساب: {self.selected_company.billing_period_months}")
        self.company_page_label.config(text=f"صفحه دفتر: {self.selected_company.page}")

        self.bill_listbox.delete(0, tk.END)
        active_bill = self.selected_company.get_current_bill()

        if active_bill:
            status = "به طور کامل پرداخت شده" if active_bill['is_paid_in_full'] else "مانده"
            balance = active_bill['total_bill_amount'] - active_bill['paid_amount']
            self.bill_listbox.insert(tk.END,
                                     f"{active_bill['month']}: {active_bill['total_bill_amount']:.2f} (پرداخت شده: {active_bill['paid_amount']:.2f}, مانده: {max(0, balance):.2f}) - {status}")
            self.make_payment_button.config(state=tk.NORMAL)
            self.generate_pdf_button.config(state=tk.NORMAL)
        else:
            self.bill_listbox.insert(tk.END, "هیچ صورتحسابی هنوز صادر نشده است.")
            self.make_payment_button.config(state=tk.DISABLED)
            self.generate_pdf_button.config(state=tk.DISABLED)

    def add_company(self):
        """Prompts for company name, area, and street, then adds a new company."""
        dialog = AddCompanyDialog(self.master)
        name = dialog.company_name
        area = dialog.company_area
        street = dialog.company_street
        owner = dialog.company_owner
        coefficient = dialog.company_coefficient
        page = dialog.company_page
        period = dialog.billing_period_months

        if name is None or area is None or street is None or owner is None or coefficient is None:
            return

        if any(c.name == name for c in self.companies):
            messagebox.showerror("خطا", "شرکتی با این نام از قبل وجود دارد.")
            return

        self.companies.append(Company(name, area, street, owner, coefficient, page, period))
        self.refresh_company_list()
        messagebox.showinfo("موفقیت", f"شرکت '{name}' اضافه شد.")

    def remove_company(self):
        """Removes the selected company."""
        if not self.selected_company:
            messagebox.showwarning("انتخابی صورت نگرفته", "لطفاً یک شرکت را برای حذف انتخاب کنید.")
            return

        confirm = messagebox.askyesno("تایید حذف",
                                      f"آیا از حذف '{self.selected_company.name}' مطمئن هستید؟")
        if confirm:
            self.companies = [c for c in self.companies if c.name != self.selected_company.name]
            self.selected_company = None
            self.refresh_company_list()
            self.clear_details()
            messagebox.showinfo("موفقیت", "شرکت حذف شد.")

    def issue_monthly_bills_for_all(self):
        """Issues or updates monthly bills for all companies."""
        
        results = []
        for company in self.companies:
            current_persian_period = get_current_persian_period(company.billing_period_months)
            success, message = company.issue_monthly_bill(current_persian_period, self.cost_per_unit_area, self.profit)
            results.append(message)
        self.refresh_company_list()
        self.display_company_details()
        messagebox.showinfo("صدور صورتحساب ماهانه", "\n".join(results))

    def make_payment(self):
        """Allows user to make a payment on the single active bill."""
        if not self.selected_company:
            messagebox.showwarning("انتخابی صورت نگرفته", "لطفاً ابتدا یک شرکت را انتخاب کنید.")
            return

        active_bill = self.selected_company.get_current_bill()
        if not active_bill:
            messagebox.showwarning("هیچ صورتحسابی وجود ندارد", "هیچ صورتحساب فعالی برای پرداخت وجود ندارد.")
            return

        remaining_balance = active_bill['total_bill_amount'] - active_bill['paid_amount']

        if remaining_balance <= 0:
            messagebox.showinfo("قبلاً پرداخت شده است", "این صورتحساب قبلاً به طور کامل پرداخت شده است.")
            return

        dialog = PaymentDialog(self.master, remaining_balance)
        payment_amount = dialog.payment_amount

        if payment_amount is None:
            return

        remaining = self.selected_company.make_payment(payment_amount)
        if remaining is not None:
            save_companies(self.companies)
            self.display_company_details()
            messagebox.showinfo("پرداخت موفق",
                                f"پرداخت {payment_amount:.2f} برای {self.selected_company.name} انجام شد.\nمانده حساب: {max(0, remaining):.2f}")
        else:
            messagebox.showerror("خطا", "داده‌های صورتحساب فعال پیدا نشد.")

    def generate_pdf_for_active_bill(self):
        selected_indices = self.company_listbox.curselection()

        if not selected_indices:
            messagebox.showwarning("خطا", "هیچ شرکتی انتخاب نشده است.")
            return
        
        selected_companies = [self.companies[i] for i in selected_indices]    
        if len(selected_companies) == 1:
            default_filename = f"{selected_companies[0].name}.pdf"
        else:
            default_filename = f"{selected_companies[0].name}_and_{len(selected_companies)-1}_more.pdf"
        
        output_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            initialfile=default_filename,
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if not output_path:
            return
        
        generate_pdf_bill_all(selected_companies, output_path)


    def generate_all_bills_pdf(self):
        """Generates a single PDF containing bills for all companies."""
        if not self.companies:
            messagebox.showwarning("خطا", "هیچ شرکتی برای تولید صورتحساب وجود ندارد.")
            return
        default_filename = f"all_companies_bills.pdf"
        output_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            initialfile=default_filename,
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if not output_path:
            return
        generate_pdf_bill_all(self.companies, output_path)

    def export_to_csv(self):
        """Exports all company data to a CSV file."""
        default_filename = f"companies_export.csv"
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile=default_filename,
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if filepath:
            export_companies_to_csv(self.companies, filepath)

    def import_from_csv(self):
        """Imports company data from a CSV file."""
        filepath = filedialog.askopenfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if filepath:
            new_companies = import_companies_from_csv(filepath)
            if new_companies is not None:
                self.companies = new_companies
                self.refresh_company_list()
                save_companies(self.companies)
                messagebox.showinfo("Import Successful", f"Successfully imported {len(self.companies)} companies.")

    def open_pdf_templates_dialog(self):
        EditPdfTemplatesDialog(self.master)


if __name__ == "__main__":
    root = tk.Tk()
    root.iconbitmap(get_resource_path("icon.ico"))
    root.option_add('*Font', 'Tahoma 10')  # Optional: Sets a Persian-friendly default font
    app = CompanyBillingApp(root)
    root.mainloop()
