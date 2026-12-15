# Ricevuta Generator

A small Python script that creates a PDF receipt for an Italian occasional service (*prestazione occasionale*).

You enter:

- your full name (the provider)
- the client name
- a short description of the service
- the gross amount in euros

For a direct client, the script calculates the 20% withholding tax (*ritenuta d'acconto*) and the net amount. If the payment came through a website like Fiverr or Upwork, the receipt shows only the amount received: no gross amount and no withholding line, because the website already took its fee. Each receipt is saved in a `ricevute` folder with the client name, for example `ricevute/Ricevuta-ExampleCompany.pdf`. A second receipt for the same client gets a number (`Ricevuta-ExampleCompany-2.pdf`), so old receipts are never replaced. The receipt is signed with an elegant signature font (Great Vibes, downloaded automatically on first run if needed).

## Requirements

- Python 3
- ReportLab

Install ReportLab with:

```bash
pip install reportlab
```

## How to use

```bash
python ricevuta_generator.py
```

Example input:

```text
Your full name: Mario Rossi
Client name: Example Company
Service description: Small Python script for CSV cleanup
Gross amount in euros (example: 100 or 100,50): 100
```

Example output:

```text
Done. Created: ricevute/Ricevuta-ExampleCompany.pdf
Withholding (20%): 20,00 EUR
Net amount: 80,00 EUR
```

## Notes

- Amounts can be written in Italian or English style, for example `100`, `100.50`, `100,50`, `1.000,50`, `1,000.50` or `100 EUR`. Money is calculated with `Decimal` and rounded to cents.
- For amounts over 77.47 EUR, the receipt includes a note about the possible 2.00 EUR stamp duty (*marca da bollo*).
- This is a learning and portfolio project, not tax advice. Italian tax rules can change and depend on your situation, so check the current rules with a qualified professional before using a receipt for real work.

## What I learned

- Reading user input with `input()`
- Converting text to numbers with `float()`
- Basic validation with `while` loops and `try` / `except`
- Creating a PDF with ReportLab
- Formatting money values for an Italian document
