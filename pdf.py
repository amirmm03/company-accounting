import os
import sys
from tkinter import messagebox

import arabic_reshaper
import jdatetime
from bidi import get_display
from reportlab.lib.pagesizes import A5
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from model import Company
from utils import get_current_persian_period


def show_price(input_float):
    integer_part = int(input_float)
    return f"{integer_part:,}"


def get_resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temporary folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)


pdfmetrics.registerFont(TTFont('PersianFont', get_resource_path('B Compset_0.ttf')))
pdfmetrics.registerFont(TTFont('PersianFontBold', get_resource_path('B Compset Bold_0.ttf')))


# --- PDF Generation ---

def get_bidi_text(persian_text):
    reshaped_text = arabic_reshaper.reshape(persian_text)
    bidi_text = get_display(reshaped_text)
    return bidi_text


def add_data_to_canvas(c: canvas.Canvas, company: Company, bill_data):
    width, height = A5
    center_x = width / 2

    # Header
    c.setFont('PersianFontBold', 18)
    c.drawCentredString(center_x, height - 1.5 * cm, get_bidi_text("ابلاغیه شارژ شهرک صنعتی شماره یک"))

    # Company Info
    c.setFont('PersianFont', 12)
    c.drawRightString(width - 1 * cm, height - 1 * cm, get_bidi_text(f"صفحه دفتر: {company.page}"))

    c.setFont('PersianFontBold', 14)
    c.drawRightString(width - 1 * cm, height - 3 * cm, get_bidi_text(f"متراژ: {company.area}"))
    c.drawRightString(width - 7 * cm, height - 3 * cm, get_bidi_text(f"خیابان: {company.street_name}"))

    c.drawRightString(width - 1 * cm, height - 5 * cm, get_bidi_text(f"جناب آقای: {company.owner_name}"))
    c.drawRightString(width - 1 * cm, height - 6 * cm, get_bidi_text(f"شرکت محترم: {company.name}"))

    c.setFont('PersianFont', 10)
    c.drawRightString(width - 12 * cm, height - 3 * cm, get_bidi_text(f"تاریخ: {jdatetime.date.today().__str__()}"))
    c.drawRightString(width - 12 * cm, height - 3.5 * cm, get_bidi_text("شماره: "))

    c.setFont('PersianFont', 12)
    now_year, now_month = get_current_persian_period(company.billing_period_months).split('/')
    

    long_text_list = [
        f"با سلام احتراماً بدینوسیله شارژ واحد صنعتی شما در ماه: {now_month} به مدت {company.billing_period_months} ماه",

        f"سال {now_year} مبلغ {show_price(bill_data['base_bill_amount'])} ریال میباشد.",

        "لطفا در اسرع وقت مبلغ یاد شده بحساب جاری بانک تجارت شماره ۱۴۴۴۰۴۲۲۵۳ و شماره شبا",

        "۸۳۰۱۸۰۰۰۰۰۰۰۰۰۱۴۴۴۰۴۲۲۵۳     و یا شماره کارت ۵۸۵۹۸۳۷۰۲۱۶۵۳۲۷۰ شرکت خدماتی شهرک",

        "صنعتی شماره یک اراک واریز و رسید بانکی را تسلیم دفتر شهرک فرمایید.",

        "ضمنا طبق بند ۴ مصوبه مورخ ۱۴۰۱/۱۲/۰۳ که در روزنامه رسمی کار و کارگر نیز چاپ گردیده است،",

        " به ازای تاخیر در پرداخت ماهیانه %۲/۵ جریمه تاخیر محاسبه و از واحد صنعتی مزبور دریافت میگردد.",

        f"۱-حق شارژ فوق = {show_price(bill_data['base_bill_amount'])}",

        f"۲-بدهی معوقه = {show_price(bill_data['previous_dept'])}",

        f"۳-جریمه تأخیر = {show_price(bill_data['penalty_amount'])}",

        f"۴-پرداخت این ماه = {show_price(bill_data['paid_amount'])}",

    ]
    distance = 7
    for text in long_text_list:
        c.drawRightString(width - 1 * cm, height - distance * cm, get_bidi_text(text))
        distance += 1

    c.setFont('PersianFontBold', 12)
    text = f'جمع کل بدهی = {show_price(bill_data["total_bill_amount"] - bill_data['paid_amount'])}'
    c.drawRightString(width - 1 * cm, height - distance * cm, get_bidi_text(text))
    distance += 1

    # Footer
    c.setFont('PersianFontBold', 14)
    c.drawString(2.3 * cm, 2.7 * cm, get_bidi_text("ابراهیم میقانی"))
    c.drawString(2 * cm, 2 * cm, get_bidi_text("مدیر عامل شرکت"))

    c.setFont('PersianFont', 12)
    c.drawRightString(width - 1 * cm, 1 * cm, get_bidi_text('شماره واحد مالی شهرک: ۰۹۹۱۲۲۸۲۰۵۶ و ۳۴۱۳۰۳۲۸'))


    # english text
    c.setFont('Helvetica', 12)
    c.drawString(width - 5.65 * cm, height - 10 * cm, 'IR')


def generate_pdf_bill_all(companies, output_filename):
    c = canvas.Canvas(output_filename, pagesize=A5)

    first_page = True

    for company in companies:

        active_bill = company.get_current_bill()
        if active_bill:
            if not first_page:
                c.showPage()  # Start a new page for the next bill
            add_data_to_canvas(c, company, active_bill)

            first_page = False

    if first_page:
        messagebox.showwarning("خطا", "هیچ صورتحساب فعالی برای تولید PDF وجود ندارد.")
    else:
        c.save()
        messagebox.showinfo("موفقیت", "فایل PDF با موفقیت تولید شد.")
