from app.database import Base, SessionLocal, engine
from app.models import HCP, Material


HCPS = [
    {"name": "Dr. Anjali Sharma", "specialty": "Cardiology", "city": "Pune", "organization": "Ruby Hall Clinic"},
    {"name": "Dr. Raj Mehta", "specialty": "Endocrinology", "city": "Pune", "organization": "Sahyadri Hospital"},
    {"name": "Dr. Priya Nair", "specialty": "Internal Medicine", "city": "Bengaluru", "organization": "Apollo Clinic"},
    {"name": "Dr. Arjun Rao", "specialty": "Cardiology", "city": "Hyderabad", "organization": "Care Hospital"},
]

MATERIALS = [
    "CardioX Efficacy Brochure",
    "CardioX Safety Brochure",
    "CardioX Dosage Guide",
    "GlucoRelief Product Monograph",
]


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        for item in HCPS:
            hcp = db.query(HCP).filter(HCP.name == item["name"]).one_or_none()
            if hcp:
                hcp.specialty = item["specialty"]
                hcp.city = item["city"]
                hcp.organization = item["organization"]
            else:
                db.add(HCP(**item))
        for name in MATERIALS:
            material = db.query(Material).filter(Material.name == name).one_or_none()
            if not material:
                db.add(Material(name=name, product_name=name.split()[0]))
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed()
    print("Seed data loaded.")

