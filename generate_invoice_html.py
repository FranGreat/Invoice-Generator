#!/usr/bin/env python3
"""
This script generates a PDF invoice from an HTML template.
It uses Jinja2 and WeasyPrint.
Install libraries: pip install Jinja2 WeasyPrint
"""

import jinja2
from weasyprint import HTML

def main():
    # --- Gather Information ---
    your_company = input("Your Company Name: ")
    your_address = input("Your Address: ")

    client_name = input("Client Name: ")
    client_address = input("Client's Address: ")

    invoice_number = input("Invoice Number: ")
    issued_date = input("Issued Date (YYYY-MM-DD): ")
    due_date = input("Due Date (YYYY-MM-DD): ")

    line_items = []
    print("\nAdd line items (type 'done' or press Enter for description to finish):")
    while True:
        description = input("Description: ")
        if description.lower() in ('done', ''):
            break
        amount = input("Amount/Quantity: ")
        unit_price = input("Unit Price: ")
        line_items.append({
            "description": description,
            "amount": float(amount),
            "unit_price": float(unit_price)
        })

    discount = float(input("Discount (flat amount): "))
    vat_percent = float(input("VAT (percentage): "))
    shipping = float(input("Shipping (flat amount): "))
    remarks = input("Remarks / Payment Instructions: ")

    # --- Calculations ---
    subtotal = sum(item['amount'] * item['unit_price'] for item in line_items)
    vat_amount = (subtotal - discount) * (vat_percent / 100)
    total = subtotal - discount + vat_amount + shipping

    # --- HTML Generation ---
    template_loader = jinja2.FileSystemLoader(searchpath="./")
    template_env = jinja2.Environment(loader=template_loader)
    template = template_env.get_template("invoice_template.html")

    context = {
        "your_company": your_company,
        "your_address": your_address,
        "client_name": client_name,
        "client_address": client_address,
        "invoice_number": invoice_number,
        "issued_date": issued_date,
        "due_date": due_date,
        "line_items": line_items,
        "subtotal": subtotal,
        "discount": discount,
        "vat_amount": vat_amount,
        "shipping": shipping,
        "total": total,
        "remarks": remarks
    }

    html_output = template.render(context)

    # --- PDF Generation ---
    pdf_file_name = f"{invoice_number}.pdf"
    HTML(string=html_output).write_pdf(pdf_file_name)

    print(f"\nInvoice saved as {pdf_file_name}")

if __name__ == "__main__":
    main()
