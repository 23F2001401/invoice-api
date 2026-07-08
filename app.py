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

    # Vendor
    m = re.search(r"Vendor:\s*(.+)", text, re.IGNORECASE)
    if m:
        vendor = m.group(1).strip()

    # Amount
    m = re.search(
        r"(?:Total Due|Amount Due|Balance Due):\s*([0-9]+(?:\.[0-9]+)?)",
        text,
        re.IGNORECASE,
    )
    if m:
        amount = float(m.group(1))

    # Currency
    m = re.search(r"\b(USD|EUR|GBP)\b", text, re.IGNORECASE)
    if m:
        currency = m.group(1).upper()

    # Date
    m = re.search(r"\b20\d{2}-\d{2}-\d{2}\b", text)
    if m:
        date = m.group(0)

    return InvoiceResponse(
        vendor=vendor,
        amount=amount,
        currency=currency,
        date=date,
    )
