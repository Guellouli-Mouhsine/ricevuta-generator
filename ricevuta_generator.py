"""Create a simple PDF receipt for an Italian occasional service.

The user enters the provider name, client name, service description and
gross amount. The script calculates the 20% withholding tax (ritenuta
d'acconto) and the net amount, then saves a PDF receipt.
"""

from datetime import date

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def ask_text(question):
    """Ask a question and keep asking until the answer is not empty."""
    while True:
        answer = input(question).strip()
        if answer:
            return answer
        print("Please write something.")


def ask_amount():
    """Ask for a positive amount. Accepts both 100.50 and 100,50."""
    while True:
        text = input("Gross amount in euros (example: 100 or 100,50): ").strip()
        try:
            amount = float(text.replace(",", "."))
        except ValueError:
            print("That is not a number. Try again.")
            continue
        if amount <= 0:
            print("The amount must be greater than 0.")
            continue
        return amount


def money(amount):
    """Format a number as Italian money text, for example: 80,00 EUR."""
    return f"{amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") + " EUR"


def create_receipt(provider, client, description, gross_amount, filename):
    withholding = round(gross_amount * 0.20, 2)
    net_amount = round(gross_amount - withholding, 2)
    today = date.today().strftime("%d/%m/%Y")

    pdf = canvas.Canvas(filename, pagesize=A4)
    width, height = A4
    y = height - 70

    def line(text, size=12, space=24, bold=False):
        nonlocal y
        pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        pdf.drawString(60, y, text)
        y -= space

    line("Ricevuta per prestazione occasionale", size=18, space=40, bold=True)
    line(f"Data: {today}")
    line(f"Prestatore: {provider}")
    line(f"Cliente: {client}", space=36)

    line("Descrizione della prestazione", bold=True)
    line(description, space=36)

    line(f"Compenso lordo: {money(gross_amount)}")
    line(f"Ritenuta d'acconto (20%): -{money(withholding)}")
    line(f"Netto a pagare: {money(net_amount)}", bold=True, space=40)

    line("Prestazione occasionale non soggetta a IVA ai sensi", size=10, space=16)
    line("dell'art. 5 del DPR 633/1972.", size=10, space=16)
    line("Ritenuta d'acconto ai sensi dell'art. 25 del DPR 600/1973,", size=10, space=16)
    line("se il cliente e' sostituto d'imposta.", size=10, space=30)

    if gross_amount > 77.47:
        line("Nota: per importi sopra 77,47 EUR puo' essere necessaria", size=10, space=16)
        line("una marca da bollo da 2,00 EUR. Verifica le regole attuali.", size=10, space=30)

    line("Firma del prestatore: ___________________________", space=30)
    pdf.save()
    return withholding, net_amount


def main():
    print("Receipt generator - prestazione occasionale")
    provider = ask_text("Your full name: ")
    client = ask_text("Client name: ")
    description = ask_text("Service description: ")
    gross_amount = ask_amount()

    filename = "ricevuta.pdf"
    withholding, net_amount = create_receipt(
        provider, client, description, gross_amount, filename
    )

    print(f"\nDone. Created: {filename}")
    print(f"Withholding (20%): {money(withholding)}")
    print(f"Net amount: {money(net_amount)}")


if __name__ == "__main__":
    main()
