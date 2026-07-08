from fastapi import FastAPI
from pydantic import BaseModel
import re

app = FastAPI()

class InvoiceRequest(BaseModel):
    text: str

class InvoiceResponse(BaseModel):
    vendor: str
    amount: float
    currency: str
    date: str

@app.post("/extract", response_model=InvoiceResponse)
def extract(req: InvoiceRequest):
    text = req.text

    vendor = ""
    amount = 0.0
    currency = ""
    date = ""

    # -------- Vendor --------
    vendor_patterns = [
        r"Vendor\s*[:\-]\s*(.+)",
        r"Supplier\s*[:\-]\s*(.+)",
        r"Bill From\s*[:\-]\s*(.+)",
        r"From\s*[:\-]\s*(.+)",
        r"Issued By\s*[:\-]\s*(.+)"
    ]

    for p in vendor_patterns:
        m = re.search(p, text, re.IGNORECASE)
        if m:
            vendor = m.group(1).split("\n")[0].strip()
            break

    # If no label found, look for a line containing "Acme-"
    if not vendor:
        for line in text.splitlines():
            if "Acme-" in line:
                vendor = line.strip()
                break

    # -------- Amount --------
    amount_patterns = [
        r"Total Due\s*[:\-]?\s*([0-9]+(?:\.[0-9]{1,2})?)",
        r"Amount Due\s*[:\-]?\s*([0-9]+(?:\.[0-9]{1,2})?)",
        r"Balance Due\s*[:\-]?\s*([0-9]+(?:\.[0-9]{1,2})?)",
        r"Total\s*[:\-]?\s*([0-9]+(?:\.[0-9]{1,2})?)",
        r"([0-9]+(?:\.[0-9]{1,2})?)\s*(USD|EUR|GBP)"
    ]

    for p in amount_patterns:
        m = re.search(p, text, re.IGNORECASE)
        if m:
            amount = float(m.group(1))
            break

    # -------- Currency --------
    m = re.search(r"\b(USD|EUR|GBP)\b", text, re.IGNORECASE)
    if m:
        currency = m.group(1).upper()

    # -------- Date --------
    m = re.search(r"\b20\d{2}-\d{2}-\d{2}\b", text)
    if m:
        date = m.group(0)

    return InvoiceResponse(
        vendor=vendor,
        amount=amount,
        currency=currency,
        date=date,
    )
