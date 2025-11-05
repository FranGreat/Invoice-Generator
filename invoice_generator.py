#!/usr/bin/env python3
"""
This script generates a PDF invoice from user input.
It uses the fpdf2 library.
Install fpdf2: pip install fpdf2
"""

from fpdf import FPDF

class PDF(FPDF):
    def header(self):
        self.set_font("Arial", "B", 15)
        self.cell(0, 10, "YOUR COMPANY", 0, 1, "L")
        self.set_font("Arial", "", 10)
        self.cell(0, 10, "www.yourwebsite.com", 0, 1, "R")
        self.ln(20)

    def footer(self):
        self.set_y(-15)
        self.set_font("Arial", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()}", 0, 0, "C")

def main():
    # --- Gather Information ---
    your_company = input("Your Company Name: ")
    your_address = input("Your Address: ")
    your_website = input("Your Website (Optional): ")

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

    # --- PDF Generation ---
    pdf = PDF()
    pdf.add_page()

    # --- Information Section ---
    pdf.set_font("Arial", "B", 12)
    y_before_info = pdf.get_y()

    # Column 1
    pdf.cell(60, 10, "CLIENT INFORMATION", 0, 1, "L")
    pdf.set_font("Arial", "", 10)
    pdf.multi_cell(60, 5, f"{client_name}\n{client_address}", 0, "L")

    # Column 2
    pdf.set_y(y_before_info)
    pdf.set_x(80)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(60, 10, "YOUR INFORMATION", 0, 1, "L")
    pdf.set_font("Arial", "", 10)
    pdf.set_x(80)
    pdf.multi_cell(60, 5, f"{your_company}\n{your_address}", 0, "L")

    # Column 3
    pdf.set_y(y_before_info)
    pdf.set_x(150)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(50, 10, "INVOICE INFORMATION", 0, 1, "R")
    pdf.set_font("Arial", "", 10)
    pdf.set_x(150)
    pdf.cell(50, 5, f"Invoice No.: {invoice_number}", 0, 1, "R")
    pdf.set_x(150)
    pdf.cell(50, 5, f"Issued on: {issued_date}", 0, 1, "R")
    pdf.set_x(150)
    pdf.cell(50, 5, f"Due date: {due_date}", 0, 1, "R")
    pdf.ln(20)

    # --- Line Items Table ---
    pdf.set_font("Arial", "B", 10)
    pdf.cell(100, 10, "DESCRIPTION", 1, 0, "C")
    pdf.cell(30, 10, "AMOUNT", 1, 0, "C")
    pdf.cell(30, 10, "UNIT", 1, 0, "C")
    pdf.cell(30, 10, "TOTAL", 1, 1, "C")

    pdf.set_font("Arial", "", 10)
    for item in line_items:
        line_total = item['amount'] * item['unit_price']
        pdf.cell(100, 10, item['description'], 1, 0, "L")
        pdf.cell(30, 10, str(item['amount']), 1, 0, "C")
        pdf.cell(30, 10, f"${item['unit_price']:.2f}", 1, 0, "R")
        pdf.cell(30, 10, f"${line_total:.2f}", 1, 1, "R")

    # --- Summary Block ---
    pdf.ln(10)
    summary_x = 130
    pdf.set_x(summary_x)
    pdf.cell(30, 10, "SUBTOTAL", 0, 0, "R")
    pdf.cell(30, 10, f"${subtotal:.2f}", 0, 1, "R")

    pdf.set_x(summary_x)
    pdf.cell(30, 10, "DISCOUNT", 0, 0, "R")
    pdf.cell(30, 10, f"-${discount:.2f}", 0, 1, "R")

    pdf.set_x(summary_x)
    pdf.cell(30, 10, "VAT", 0, 0, "R")
    pdf.cell(30, 10, f"${vat_amount:.2f}", 0, 1, "R")

    pdf.set_x(summary_x)
    pdf.cell(30, 10, "SHIPPING", 0, 0, "R")
    pdf.cell(30, 10, f"${shipping:.2f}", 0, 1, "R")

    pdf.set_font("Arial", "B", 12)
    pdf.set_x(summary_x)
    pdf.cell(30, 10, "TOTAL", 0, 0, "R")
    pdf.cell(30, 10, f"${total:.2f}", 0, 1, "R")

    # --- Footer ---
    pdf.set_y(-50)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "REMARKS / PAYMENT INSTRUCTIONS", 0, 1, "L")
    pdf.set_font("Arial", "", 10)
    pdf.multi_cell(0, 5, remarks, 0, "L")

    # --- Save PDF ---
    pdf_file_name = f"{invoice_number}.pdf"
    pdf.output(pdf_file_name)
    print(f"\nInvoice saved as {pdf_file_name}")

if __name__ == "__main__":
    main()
