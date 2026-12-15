"""Create a simple PDF receipt for an Italian occasional service.

The user enters the provider name, client name, service description and
gross amount. The script calculates the 20% withholding tax (ritenuta
d'acconto) and the net amount, then saves a PDF receipt signed with an
elegant signature font.
"""

import re
import urllib.request
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

SIGNATURE = "Guellouli"
FONT_URL = (
    "https://github.com/google/fonts/raw/main/ofl/greatvibes/"
    "GreatVibes-Regular.ttf"
)
FONT_PATH = Path(__file__).parent / "fonts" / "GreatVibes-Regular.ttf"
RECEIPTS_DIR = Path(__file__).parent / "ricevute"
CENT = Decimal("0.01")


def ask_text(question):
    """Ask a question and keep asking until the answer is not empty."""
    while True:
        answer = input(question).strip()
        if answer:
            return answer
        print("Please write something.")


def parse_amount(text):
    """Read an amount written in Italian or English style.

    Accepted examples: 100, 100.50, 100,50, 1.000,50, 1,000.50,
    100 EUR, 100 euro sign. Returns a Decimal rounded to cents.
    """
    cleaned = (
        text.strip()
        .replace("€", "")
        .replace("EUR", "")
        .replace("eur", "")
        .replace(" ", "")
        .replace("\u00a0", "")
    )
    if not cleaned:
        raise InvalidOperation

    if "," in cleaned and "." in cleaned:
        # The last separator is the decimal separator.
        if cleaned.rfind(",") > cleaned.rfind("."):
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        if cleaned.count(",") > 1:
            cleaned = cleaned.replace(",", "")
        else:
            cleaned = cleaned.replace(",", ".")
    elif cleaned.count(".") > 1:
        parts = cleaned.split(".")
        if len(parts[-1]) == 3:
            cleaned = cleaned.replace(".", "")
        else:
            cleaned = "".join(parts[:-1]) + "." + parts[-1]

    return Decimal(cleaned).quantize(CENT, rounding=ROUND_HALF_UP)


def ask_yes_no(question):
    """Ask a yes/no question. Accepts yes/no and si/no."""
    while True:
        answer = input(question).strip().lower()
        if answer in ("yes", "y", "si", "sì", "s"):
            return True
        if answer in ("no", "n"):
            return False
        print("Please write yes or no.")


def ask_amount(label="Gross amount"):
    """Ask for a positive amount, in Italian or English style."""
    while True:
        text = input(f"{label} in euros (example: 100 or 1.000,50): ")
        try:
            amount = parse_amount(text)
        except InvalidOperation:
            print("That is not a number. Try again.")
            continue
        if amount <= 0:
            print("The amount must be greater than 0.")
            continue
        return amount


def money(amount):
    """Format a Decimal as Italian money text, for example: 80,00 EUR."""
    text = f"{amount:,.2f}"
    text = text.replace(",", "X").replace(".", ",").replace("X", ".")
    return text + " EUR"


def receipt_path(client):
    """Return a new path like ricevute/Ricevuta-MarioRossi.pdf.

    Spaces and characters that Windows does not allow in file names are
    removed. If a receipt for the same client already exists, a number is
    added (Ricevuta-MarioRossi-2.pdf) so old receipts are never replaced.
    """
    safe_name = re.sub(r"[^A-Za-z0-9_-]+", "", client.replace(" ", ""))
    if not safe_name:
        safe_name = "Cliente"
    RECEIPTS_DIR.mkdir(parents=True, exist_ok=True)
    path = RECEIPTS_DIR / f"Ricevuta-{safe_name}.pdf"
    number = 2
    while path.exists():
        path = RECEIPTS_DIR / f"Ricevuta-{safe_name}-{number}.pdf"
        number += 1
    return path


def signature_font():
    """Return an elegant signature font, downloading it once if needed."""
    try:
        if not FONT_PATH.exists():
            FONT_PATH.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(FONT_URL, FONT_PATH)
        pdfmetrics.registerFont(TTFont("GreatVibes", str(FONT_PATH)))
        return "GreatVibes"
    except Exception:
        # Offline or download problem: use an elegant italic fallback.
        return "Times-Italic"


def create_receipt(provider, client, description, gross_amount, filename,
                   via_website=False):
    withholding = (gross_amount * Decimal("0.20")).quantize(
        CENT, rounding=ROUND_HALF_UP
    )
    net_amount = gross_amount - withholding
    today = date.today().strftime("%d/%m/%Y")

    pdf = canvas.Canvas(str(filename), pagesize=A4)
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

    if via_website:
        # The website already took its fee: show only the money received.
        # No gross amount and no withholding line on the receipt.
        line(f"Importo ricevuto: {money(gross_amount)}", bold=True, space=40)
        line("Pagamento ricevuto tramite piattaforma online.", size=10, space=30)
    else:
        line(f"Compenso lordo: {money(gross_amount)}")
        line(f"Ritenuta d'acconto (20%): -{money(withholding)}")
        line(f"Netto a pagare: {money(net_amount)}", bold=True, space=40)

        line("Prestazione occasionale non soggetta a IVA ai sensi", size=10, space=16)
        line("dell'art. 5 del DPR 633/1972.", size=10, space=16)
        line("Ritenuta d'acconto ai sensi dell'art. 25 del DPR 600/1973,", size=10, space=16)
        line("se il cliente e' sostituto d'imposta.", size=10, space=30)

    if gross_amount > Decimal("77.47"):
        line("Nota: per importi sopra 77,47 EUR puo' essere necessaria", size=10, space=16)
        line("una marca da bollo da 2,00 EUR. Verifica le regole attuali.", size=10, space=30)

    line("Firma del prestatore:", space=10)
    pdf.setFont(signature_font(), 36)
    pdf.drawString(70, y - 38, SIGNATURE)
    y -= 58
    pdf.line(60, y, 300, y)
    pdf.save()
    return withholding, net_amount


def main():
    print("Receipt generator - prestazione occasionale")
    provider = ask_text("Your full name: ")
    client = ask_text("Client name: ")
    description = ask_text("Service description: ")
    via_website = ask_yes_no(
        "Did you receive the payment through a website "
        "like Fiverr or Upwork? (yes/no): "
    )
    if via_website:
        amount = ask_amount("Amount received")
    else:
        amount = ask_amount("Gross amount")

    filename = receipt_path(client)
    withholding, net_amount = create_receipt(
        provider, client, description, amount, filename,
        via_website=via_website,
    )

    print(f"\nDone. Created: {filename}")
    if via_website:
        print(f"Amount received: {money(amount)}")
    else:
        print(f"Withholding (20%): {money(withholding)}")
        print(f"Net amount: {money(net_amount)}")


if __name__ == "__main__":
    main()
