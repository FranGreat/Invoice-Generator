#!/usr/bin/env python3
"""
This script creates a web-based invoice generator using Flask and fpdf2.
Install Flask and fpdf2: pip install Flask fpdf2
"""

from flask import Flask, render_template, request, make_response
from fpdf import FPDF

app = Flask(__name__)

class PDF(FPDF):
    def __init__(self, your_company, your_address, your_website):
        super().__init__()
        self.your_company = your_company
        self.your_address = your_address
        self.your_website = your_website

    def header(self):
        # Logo
        try:
            self.image("logo.png", 10, 8, 33)
        except FileNotFoundError:
            pass # Do nothing if logo not found

        # Company Info
        self.set_y(10)
        self.set_x(50)
        self.set_font("Arial", "B", 20)
        self.cell(0, 10, self.your_company, 0, 1, "L")
        self.set_font("Arial", "", 10)
        self.set_x(50)
        self.cell(0, 10, self.your_address, 0, 1, "L")
        self.set_x(50)
        self.cell(0, 10, self.your_website, 0, 1, "L")
        self.ln(20)

    def footer(self):
        self.set_y(-15)
        self.set_font("Arial", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()}", 0, 0, "C")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/generate_invoice", methods=["POST"])
def generate_invoice():
    # --- Gather Information ---
    your_company = request.form.get("your_company")
    your_address = request.form.get("your_address")
    your_website = request.form.get("your_website")
    client_name = request.form.get("client_name")
    client_address = request.form.get("client_address")
    invoice_number = request.form.get("invoice_number")
    issued_date = request.form.get("issued_date")
    due_date = request.form.get("due_date")
    purchase_order = request.form.get("purchase_order")
    supplier_id = request.form.get("supplier_id")
    payment_method = request.form.get("payment_method")

    descriptions = request.form.getlist("description[]")
    amounts = request.form.getlist("amount[]")
    unit_prices = request.form.getlist("unit_price[]")

    line_items = []
    for i in range(len(descriptions)):
        if descriptions[i] and amounts[i] and unit_prices[i]:
            try:
                line_items.append({
                    "description": descriptions[i],
                    "amount": float(amounts[i]),
                    "unit_price": float(unit_prices[i])
                })
            except ValueError:
                pass  # Ignore line items with invalid numbers

    # --- Calculations ---
    total = sum(item['amount'] * item['unit_price'] for item in line_items)

    # --- PDF Generation ---
    pdf = PDF(your_company=your_company, your_address=your_address, your_website=your_website)
    pdf.add_page()

    # --- Invoice Title ---
    pdf.set_fill_color(255, 255, 0) # Yellow
    pdf.set_font("Arial", "B", 20)
    pdf.cell(80, 20, "INVOICE", 0, 1, "C", True)
    pdf.ln(10)

    # --- Information Section ---
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "Invoice to:", 0, 1, "L")
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 10, client_name, 0, 1, "L")
    pdf.multi_cell(0, 10, client_address, 0, "L")

    pdf.set_y(100)
    pdf.set_x(130)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, f"Invoice: {invoice_number}", 0, 1, "L")
    pdf.set_x(130)
    pdf.cell(0, 10, f"Purchase order: {purchase_order}", 0, 1, "L")
    pdf.set_x(130)
    pdf.cell(0, 10, f"Supplier ID: {supplier_id}", 0, 1, "L")
    pdf.set_x(130)
    pdf.cell(0, 10, f"Date: {issued_date}", 0, 1, "L")
    pdf.ln(20)

    # --- Line Items Table ---
    pdf.set_font("Arial", "B", 10)
    pdf.cell(100, 10, "Description", 1, 0, "C")
    pdf.cell(30, 10, "Quantity", 1, 0, "C")
    pdf.cell(30, 10, "Unit price", 1, 0, "C")
    pdf.cell(30, 10, "Amount GBP", 1, 1, "C")

    pdf.set_font("Arial", "", 10)
    for item in line_items:
        line_total = item['amount'] * item['unit_price']
        pdf.cell(100, 10, item['description'], 1, 0, "L")
        pdf.cell(30, 10, str(item['amount']), 1, 0, "C")
        pdf.cell(30, 10, f"\u00a3{item['unit_price']:.2f}", 1, 0, "R")
        pdf.cell(30, 10, f"\u00a3{line_total:.2f}", 1, 1, "R")

    # --- Summary Block ---
    pdf.ln(10)
    summary_x = 130
    pdf.set_font("Arial", "B", 12)
    pdf.set_x(summary_x)
    pdf.cell(30, 10, "Total", 0, 0, "R")
    pdf.cell(30, 10, f"\u00a3{total:.2f}", 0, 1, "R")

    # --- Payment Method & Signature ---
    pdf.set_y(220)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "PAYMENT METHOD", 0, 1, "L")
    pdf.set_font("Arial", "", 10)
    pdf.multi_cell(0, 5, payment_method, 0, "L")

    try:
        pdf.image("signature.png", 150, 230, 40)
    except FileNotFoundError:
        pass # Do nothing if signature not found

    pdf.set_y(250)
    pdf.set_x(150)
    pdf.cell(0, 10, "Authorized Signed", 0, 1, "L")

    # --- Create Response ---
    pdf_file_name = f"{invoice_number}.pdf"
    response = make_response(bytes(pdf.output(dest='S')))
    response.headers.set('Content-Disposition', 'attachment', filename=pdf_file_name)
    response.headers.set('Content-Type', 'application/pdf')
    return response

if __name__ == "__main__":
    app.run(debug=True)