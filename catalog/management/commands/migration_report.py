from django.core.management.base import BaseCommand

from catalog.models import Product


class Command(BaseCommand):
    help = "migration課題の最新schemaと商品dataを表示する"

    def handle(self, *args, **options):
        field_names = {field.name for field in Product._meta.fields}
        if not {"sku", "status"} <= field_names:
            self.stdout.write("TODO: status backfillとsku renameを完了してください")
            return
        self.stdout.write(str(Product.objects.order_by("id").first()))
