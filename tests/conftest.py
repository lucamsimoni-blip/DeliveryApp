
import os

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.models.restaurante import Restaurante
from app.main import app


load_dotenv()


# Conexión exclusiva para pruebas
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

if not DB_USER or not DB_PASSWORD:
    raise ValueError(
        "Faltan las credenciales de PostgreSQL en el archivo .env"
    )


TEST_DATABASE_URL = (
    f"postgresql+psycopg://{DB_USER}:{DB_PASSWORD}"
    "@localhost:5432/delivery_test_db"
)


engine_test = create_engine(TEST_DATABASE_URL)


TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine_test
)


@pytest.fixture(scope="session", autouse=True)
def preparar_base_pruebas():
    Base.metadata.create_all(bind=engine_test)

    yield

    Base.metadata.drop_all(bind=engine_test)
    engine_test.dispose()


@pytest.fixture
def db():
    connection = engine_test.connect()
    transaction = connection.begin()

    session = TestingSessionLocal(bind=connection)

    try:
        restaurante = Restaurante(
            id=1,
            nombre="Restaurante de prueba",
            telefono="3510000000",
            direccion="Dirección de prueba",
            activo=True
        )

        session.add(restaurante)
        session.flush()

        yield session

    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db):
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.clear()
