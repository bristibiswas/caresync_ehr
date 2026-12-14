from sqlalchemy import select

import app.core.model_registry  # noqa: F401
from app.core.database import SessionLocal
from app.modules.pharmacy.models import Medicine

MEDICINES = [
    ("Paracetamol", "500 mg", "tablet"),
    ("Ibuprofen", "400 mg", "tablet"),
    ("Amoxicillin", "500 mg", "capsule"),
    ("Cetirizine", "10 mg", "tablet"),
    ("Metformin", "500 mg", "tablet"),
    ("Amlodipine", "5 mg", "tablet"),
    ("Atorvastatin", "10 mg", "tablet"),
    ("Omeprazole", "20 mg", "capsule"),
    ("Salbutamol", "100 mcg", "inhaler"),
    ("Oral rehydration salts", "21 g", "sachet"),
]

with SessionLocal() as db:
    added = 0
    for name, strength, form in MEDICINES:
        exists = db.scalar(
            select(Medicine.id).where(
                Medicine.name == name, Medicine.strength == strength, Medicine.form == form
            )
        )
        if exists is None:
            db.add(Medicine(name=name, strength=strength, form=form))
            added += 1
    db.commit()
    print(f"Added {added} medicine(s).")