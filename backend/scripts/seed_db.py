"""Idempotent seed script — safe to run multiple times.

Usage:
    cd backend
    python -m scripts.seed_db
"""

from sqlalchemy.orm import Session

from app.core.security import hash_pin
from app.db.session import SessionLocal
from app.db.models.entities import (
    MenuCategory,
    Product,
    ProductVariant,
    StaffAccount,
    Store,
    Table,
    Tenant,
)


def get_or_create(db: Session, model, defaults: dict | None = None, **kwargs):
    """Return existing row or create a new one. Lookup by **kwargs."""
    instance = db.query(model).filter_by(**kwargs).first()
    if instance:
        return instance, False
    params = {**kwargs, **(defaults or {})}
    instance = model(**params)
    db.add(instance)
    db.flush()
    return instance, True


def seed(db: Session) -> None:
    # --- Tenant & Store ---
    tenant, _ = get_or_create(db, Tenant, name="Demo")
    store, _ = get_or_create(db, Store, tenant_id=tenant.id, name="Sucursal Centro")

    # --- Tables (1-20) ---
    for i in range(1, 21):
        get_or_create(db, Table, store_id=store.id, code=str(i))

    # --- Staff ---
    pin_hash = hash_pin("1234")
    staff_data = [
        {"username": "admin", "sector": "ADMIN"},
        {"username": "cocina1", "sector": "KITCHEN"},
        {"username": "bar1", "sector": "BAR"},
        {"username": "mozo1", "sector": "WAITER"},
    ]
    for s in staff_data:
        get_or_create(
            db,
            StaffAccount,
            store_id=store.id,
            username=s["username"],
            defaults={"sector": s["sector"], "pin_hash": pin_hash},
        )

    # --- Categories ---
    categories_data = [
        "Entradas",
        "Ensaladas",
        "Carnes",
        "Pastas",
        "Pizzas",
        "Bebidas",
        "Cervezas",
        "Postres",
        "Cafeteria",
    ]
    categories = {}
    for idx, name in enumerate(categories_data):
        cat, _ = get_or_create(
            db,
            MenuCategory,
            store_id=store.id,
            name=name,
            defaults={"sort_order": idx},
        )
        categories[name] = cat

    # --- Products ---
    products_data = [
        ("Empanadas (x3)", "Entradas", 4500, "KITCHEN"),
        ("Provoleta", "Entradas", 5200, "KITCHEN"),
        ("Ensalada Caesar", "Ensaladas", 6000, "KITCHEN"),
        ("Bife de Chorizo", "Carnes", 12000, "KITCHEN"),
        ("Ravioles de Ricotta", "Pastas", 8500, "KITCHEN"),
        ("Pizza Muzzarella", "Pizzas", 7500, "KITCHEN"),
        ("Coca-Cola 500ml", "Bebidas", 2500, "BAR"),
        ("Agua Mineral", "Bebidas", 2000, "BAR"),
        ("IPA Artesanal", "Cervezas", 4000, "BAR"),
        ("Flan Casero", "Postres", 4500, "KITCHEN"),
    ]
    products = {}
    for name, cat_name, price, sector in products_data:
        prod, _ = get_or_create(
            db,
            Product,
            store_id=store.id,
            name=name,
            defaults={
                "category_id": categories[cat_name].id,
                "base_price": price,
                "fulfillment_sector": sector,
            },
        )
        products[name] = prod

    # --- Variants ---
    variants_data = [
        ("Bife de Chorizo", "Punto medio", 0),
        ("Bife de Chorizo", "Bien cocido", 0),
        ("Pizza Muzzarella", "Grande", 2500),
        ("Pizza Muzzarella", "Chica", 0),
    ]
    for prod_name, var_name, extra in variants_data:
        get_or_create(
            db,
            ProductVariant,
            product_id=products[prod_name].id,
            name=var_name,
            defaults={"extra_price": extra},
        )

    db.commit()
    print("Seed completed successfully.")


def main() -> None:
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
