import sys
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.database import Base
from app.models import HCP, Material


@pytest.fixture()
def db():
    engine = create_engine("sqlite+pysqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    session = TestingSession()
    session.add_all(
        [
            HCP(name="Dr. Anjali Sharma", specialty="Cardiology", city="Pune", organization="Ruby Hall Clinic"),
            HCP(name="Dr. Raj Mehta", specialty="Endocrinology", city="Pune", organization="Sahyadri Hospital"),
            HCP(name="Dr. Priya Nair", specialty="Internal Medicine", city="Bengaluru", organization="Apollo Clinic"),
            HCP(name="Dr. Arjun Rao", specialty="Cardiology", city="Hyderabad", organization="Care Hospital"),
            Material(name="CardioX Efficacy Brochure", product_name="CardioX"),
            Material(name="CardioX Safety Brochure", product_name="CardioX"),
        ]
    )
    session.commit()
    try:
        yield session
    finally:
        session.close()

