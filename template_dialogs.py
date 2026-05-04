import tkinter as tk
from tkinter import messagebox
from utils import load_pdf_templates, save_pdf_templates

class EditPdfTemplatesDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("ویرایش متن‌های PDF")
        self.geometry("650x650")
        
        self.templates = load_pdf_templates()
        
        # Use a Persian-friendly font to make editing easier
        persian_font = ('Tahoma', 11)

        # Header
        tk.Label(self, text="تیتر (Header):", font=persian_font).pack(anchor='e', padx=20, pady=(10, 0))
        self.header_entry = tk.Entry(self, width=80, justify='right', font=persian_font)
        self.header_entry.pack(padx=20, pady=5)
        self.header_entry.insert(0, self.templates.get('header', ''))

        # Body Text (Multiline)
        tk.Label(self, text="متن اصلی (متغیرها: {month}, {period}, {year}, {base_amount}):", font=persian_font).pack(anchor='e', padx=20, pady=(10, 0))
        self.body_text = tk.Text(self, height=12, width=80, font=persian_font)
        self.body_text.pack(padx=20, pady=5)
        
        # Configure right alignment for the multiline text widget
        self.body_text.tag_configure('rtl', justify='right')
        self.body_text.insert("1.0", self.templates.get('body', ''))
        self.body_text.tag_add('rtl', '1.0', tk.END)

        # Footer Details
        tk.Label(self, text="نام مدیر عامل:", font=persian_font).pack(anchor='e', padx=20, pady=(10, 0))
        self.manager_name_entry = tk.Entry(self, width=80, justify='right', font=persian_font)
        self.manager_name_entry.pack(padx=20, pady=5)
        self.manager_name_entry.insert(0, self.templates.get('manager_name', ''))

        tk.Label(self, text="عنوان مدیر:", font=persian_font).pack(anchor='e', padx=20, pady=(10, 0))
        self.manager_title_entry = tk.Entry(self, width=80, justify='right', font=persian_font)
        self.manager_title_entry.pack(padx=20, pady=5)
        self.manager_title_entry.insert(0, self.templates.get('manager_title', ''))

        tk.Label(self, text="متن تماس فوتر:", font=persian_font).pack(anchor='e', padx=20, pady=(10, 0))
        self.footer_contact_entry = tk.Entry(self, width=80, justify='right', font=persian_font)
        self.footer_contact_entry.pack(padx=20, pady=5)
        self.footer_contact_entry.insert(0, self.templates.get('footer_contact', ''))

        # Save Button
        tk.Button(self, text="ذخیره متن‌ها", font=persian_font, command=self.save_data).pack(pady=20)

    def save_data(self):
        new_templates = {
            "header": self.header_entry.get(),
            "body": self.body_text.get("1.0", tk.END).strip(),
            "manager_name": self.manager_name_entry.get(),
            "manager_title": self.manager_title_entry.get(),
            "footer_contact": self.footer_contact_entry.get()
        }
        save_pdf_templates(new_templates)
        messagebox.showinfo("موفقیت", "متن‌های PDF با موفقیت ذخیره شدند.", parent=self)
        self.destroy()