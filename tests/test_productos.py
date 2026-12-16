
from sqlalchemy import text

import pytest
from pydantic import ValidationError

from app.schemas.producto import ProductoCreate, ProductoUpdate
from app.services.producto_service import (
    crear_producto,
    listar_productos,
    obtener_producto,
    actualizar_producto,
    eliminar_producto
)


def test_crear_producto_con_datos_validos():
    producto = ProductoCreate(
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=8500,
        disponible=True
    )

    assert producto.nombre == "Hamburguesa"
    assert producto.precio == 8500
    assert producto.disponible is True


def test_producto_rechaza_precio_cero():
    with pytest.raises(ValidationError):
        ProductoCreate(
            nombre="Hamburguesa",
            precio=0
        )


def test_producto_rechaza_nombre_demasiado_corto():
    with pytest.raises(ValidationError):
        ProductoCreate(
            nombre="A",
            precio=8500
        )


def test_producto_rechaza_precio_negativo():
    with pytest.raises(ValidationError):
        ProductoCreate(
            nombre="Hamburguesa",
            precio=-500
        )


def test_conexion_base_de_datos(db):
    resultado = db.execute(text("SELECT 1"))

    assert resultado.scalar() == 1


def test_crear_producto_en_base_de_datos(db):
    datos = ProductoCreate(
        nombre="Pizza muzzarella",
        descripcion="Pizza grande de muzzarella",
        precio=12000,
        disponible=True
    )

    producto = crear_producto(db, datos, 1)

    assert producto.id is not None
    assert producto.nombre == "Pizza muzzarella"
    assert producto.precio == 12000
    assert producto.disponible is True
    assert producto.restaurante_id == 1


def test_listar_productos(db):
    datos = ProductoCreate(
        nombre="Empanadas",
        descripcion="Docena de empanadas",
        precio=15000,
        disponible=True
    )

    crear_producto(db, datos, 1)

    productos = listar_productos(db, 1)

    assert len(productos) == 1
    assert productos[0].nombre == "Empanadas"


def test_obtener_producto_por_id(db):
    datos = ProductoCreate(
        nombre="Milanesa napolitana",
        descripcion="Milanesa con salsa y queso",
        precio=18000,
        disponible=True
    )

    producto_creado = crear_producto(db, datos, 1)

    producto_encontrado = obtener_producto(
        db,
        producto_creado.id,
        1
    )

    assert producto_encontrado is not None
    assert producto_encontrado.id == producto_creado.id
    assert producto_encontrado.nombre == "Milanesa napolitana"


def test_obtener_producto_inexistente(db):
    producto = obtener_producto(db, 9999, 1)

    assert producto is None


def test_actualizar_producto(db):
    datos_iniciales = ProductoCreate(
        nombre="Hamburguesa simple",
        descripcion="Hamburguesa con carne y pan",
        precio=8000,
        disponible=True
    )

    producto = crear_producto(db, datos_iniciales, 1)

    nuevos_datos = ProductoUpdate(
        nombre="Hamburguesa completa",
        descripcion="Hamburguesa con carne, queso y verduras",
        precio=11000,
        disponible=False
    )

    producto_actualizado = actualizar_producto(
        db,
        producto,
        nuevos_datos
    )

    assert producto_actualizado.nombre == "Hamburguesa completa"
    assert producto_actualizado.precio == 11000
    assert producto_actualizado.disponible is False


def test_eliminar_producto(db):
    datos = ProductoCreate(
        nombre="Pizza de fugazzeta",
        descripcion="Pizza con cebolla y queso",
        precio=14000,
        disponible=True
    )

    producto = crear_producto(db, datos, 1)

    eliminar_producto(db, producto)

    producto_eliminado = obtener_producto(
        db,
        producto.id,
        1
    )

    assert producto_eliminado is None
