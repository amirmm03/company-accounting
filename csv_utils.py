from tkinter import messagebox

import csv

from model import Company


def export_companies_to_csv(companies, filepath):
    """Exports a list of Company objects to a CSV file."""
    if not companies:
        messagebox.showwarning("No Data", "No companies to export.")
        return

    try:
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            # Define the fieldnames for the CSV header
            fieldnames = ['name', 'area', 'street_name', 'owner_name', 'charging_coefficient', 'page']

            # Find the most recent bill month to include in the header
            all_bill_months = set()
            for company in companies:
                for bill in company.bills:
                    all_bill_months.add(bill['month'])

            # Sort the bill months to ensure a consistent column order
            sorted_bill_months = sorted(list(all_bill_months))
            bill_fieldnames = []
            for month in sorted_bill_months:
                bill_fieldnames.append(f"Bill_{month}_Base")
                bill_fieldnames.append(f"Bill_{month}_Penalty")
                bill_fieldnames.append(f"Bill_{month}_Previous")
                bill_fieldnames.append(f"Bill_{month}_Total")
                bill_fieldnames.append(f"Bill_{month}_Paid")
                bill_fieldnames.append(f"Bill_{month}_IsPaid")

            fieldnames.extend(bill_fieldnames)

            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for company in companies:
                row_data = company.to_dict()

                row_for_csv = {
                    'name': row_data['name'],
                    'area': row_data['area'],
                    'street_name': row_data['street_name'],
                    'owner_name': row_data['owner_name'],
                    'charging_coefficient': row_data['charging_coefficient'],
                    'page': row_data['page'],
                }

                for bill in row_data['bills']:
                    month = bill['month']
                    row_for_csv[f"Bill_{month}_Base"] = bill['base_bill_amount']
                    row_for_csv[f"Bill_{month}_Penalty"] = bill['penalty_amount']
                    row_for_csv[f"Bill_{month}_Previous"] = bill['previous_dept']
                    row_for_csv[f"Bill_{month}_Total"] = bill['total_bill_amount']
                    row_for_csv[f"Bill_{month}_Paid"] = bill['paid_amount']
                    row_for_csv[f"Bill_{month}_IsPaid"] = bill['is_paid_in_full']

                writer.writerow(row_for_csv)
        messagebox.showinfo("Export Successful", f"Data successfully exported to {filepath}")
    except Exception as e:
        messagebox.showerror("Export Error", f"An error occurred: {e}")


def import_companies_from_csv(filepath):
    """Imports companies and their bills from a CSV file."""
    try:
        new_companies = []
        with open(filepath, 'r', newline='', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Basic validation
                if 'name' not in row or 'area' not in row:
                    continue

                # Create the Company object
                company = Company(
                    name=row['name'],
                    area=float(row['area']),
                    street_name=row.get('street_name', ''),
                    owner_name=row.get('owner_name', ''),
                    charging_coefficient=float(row.get('charging_coefficient', 1.0)),
                    page=int(row['page']),
                )

                # Reconstruct bills from CSV columns
                company.bills = []
                for key, value in row.items():
                    if key.startswith("Bill_") and key.endswith("_Total"):
                        month = key.replace("Bill_", "").replace("_Total", "")

                        try:
                            # Reconstruct all bill data for a given month
                            base_bill_amount = float(row.get(f"Bill_{month}_Base", 0.0))
                            penalty_amount = float(row.get(f"Bill_{month}_Penalty", 0.0))
                            previous_dept = float(row.get(f"Bill_{month}_Previous", 0.0))

                            total_amount = float(value)
                            paid_amount = float(row.get(f"Bill_{month}_Paid", 0.0))
                            is_paid_in_full = row.get(f"Bill_{month}_IsPaid", 'False').lower() == 'true'

                            # Add to the company's bills list
                            company.bills.append({
                                'month': month,
                                'base_bill_amount': base_bill_amount,
                                'penalty_amount': penalty_amount,
                                'previous_dept': previous_dept,
                                'total_bill_amount': total_amount,
                                'paid_amount': paid_amount,
                                'is_paid_in_full': is_paid_in_full
                            })
                        except (ValueError, KeyError) as e:
                            print(f"Skipping malformed bill data for month {month}: {e}")
                            continue

                new_companies.append(company)

        # Confirm and return the new list of companies
        confirm = messagebox.askyesno("Confirm Import",
                                      f"Are you sure you want to import data from this file? This will replace your current data with the {len(new_companies)} companies found in the CSV.")
        if confirm:
            return new_companies
        return None

    except FileNotFoundError:
        messagebox.showerror("Error", "File not found.")
        return None
    except Exception as e:
        messagebox.showerror("Import Error", f"An error occurred: {e}")
        return None