from django.db import models


class Product(models.Model):
    product_code = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=80)

    def __str__(self):
        return f"{self.product_code}: {self.name}"

    # TODO: status追加・backfill・NOT NULL化・skuへのrenameをmigrationで行う
