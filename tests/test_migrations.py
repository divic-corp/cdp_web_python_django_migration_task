import importlib
from pathlib import Path

import pytest
from django.db import connection
from django.db.migrations.executor import MigrationExecutor

from catalog.models import Product

pytestmark = pytest.mark.django_db(transaction=True)

APP = "migration_catalog"
INITIAL = (APP, "0001_initial")
LATEST = (APP, "0004_rename_product_code_to_sku")
MIGRATIONS = Path(__file__).parents[1] / "catalog" / "migrations"
REQUIRED_FILES = [
    "0002_add_status_and_backfill.py",
    "0003_require_status.py",
    "0004_rename_product_code_to_sku.py",
]


def migrate_to(target):
    executor = MigrationExecutor(connection)
    executor.migrate([target])
    return executor.loader.project_state([target]).apps


def test_product_model_can_store_basic_row():
    field_names = {field.name for field in Product._meta.fields}
    attributes = {"name": "コーヒー豆"}
    attributes["sku" if "sku" in field_names else "product_code"] = "coffee-001"
    if "status" in field_names:
        attributes["status"] = "active"

    product = Product.objects.create(**attributes)

    assert product.id is not None


def test_required_migrations_use_staged_operations():
    missing = [name for name in REQUIRED_FILES if not (MIGRATIONS / name).exists()]
    assert missing == []

    add_module = importlib.import_module(
        "catalog.migrations.0002_add_status_and_backfill"
    )
    rename_module = importlib.import_module(
        "catalog.migrations.0004_rename_product_code_to_sku"
    )
    assert [
        type(operation).__name__ for operation in add_module.Migration.operations
    ] == [
        "AddField",
        "RunPython",
    ]
    assert type(rename_module.Migration.operations[0]).__name__ == "RenameField"


def test_forward_reverse_and_reapply_preserve_existing_product():
    missing = [name for name in REQUIRED_FILES if not (MIGRATIONS / name).exists()]
    if missing:
        pytest.fail(f"missing migrations: {missing}")

    initial_apps = migrate_to(INITIAL)
    LegacyProduct = initial_apps.get_model(APP, "Product")
    legacy = LegacyProduct.objects.create(product_code="coffee-002", name="保存対象")

    latest_apps = migrate_to(LATEST)
    CurrentProduct = latest_apps.get_model(APP, "Product")
    current = CurrentProduct.objects.get(id=legacy.id)
    assert (current.sku, current.name, current.status) == (
        "coffee-002",
        "保存対象",
        "active",
    )

    reverted_apps = migrate_to(INITIAL)
    RevertedProduct = reverted_apps.get_model(APP, "Product")
    assert RevertedProduct.objects.get(id=legacy.id).product_code == "coffee-002"

    reapplied_apps = migrate_to(LATEST)
    ReappliedProduct = reapplied_apps.get_model(APP, "Product")
    assert ReappliedProduct.objects.get(id=legacy.id).status == "active"
