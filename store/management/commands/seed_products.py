import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.core.management.color import no_style
from django.db import connection, transaction

from store.models import Category, Product


class Command(BaseCommand):
    """Load the catalogue used by the React frontend into the database.

    The frontend sends product IDs from ecommerce/data/data.js when adding to
    the cart, so those exact IDs must exist in the Product table.
    """

    help = "Seed categories and products from store/data/products.json"

    def handle(self, *args, **options):
        data_path = Path(settings.BASE_DIR) / "store" / "data" / "products.json"
        if not data_path.exists():
            self.stderr.write(self.style.ERROR(f"Missing seed file: {data_path}"))
            return

        products = json.loads(data_path.read_text(encoding="utf-8"))

        with transaction.atomic():
            for item in products:
                category, _ = Category.objects.get_or_create(
                    name=item["category"]
                )
                Product.objects.update_or_create(
                    id=item["id"],
                    defaults={
                        "name": item["name"],
                        "price": item["price"],
                        "category": category,
                        "defaultSize": item.get("defaultSize", "L"),
                        "image": item["image"],
                        "new_hit": item.get("new_hit", False),
                        # The frontend catalogue ships with quantity 0; give the
                        # seeded products real stock so cart validation passes.
                        "quantity": item.get("quantity") or 50,
                    },
                )

            # Products were inserted with explicit IDs, so move the Postgres
            # sequence past the highest ID to avoid collisions later.
            with connection.cursor() as cursor:
                for statement in connection.ops.sequence_reset_sql(
                    no_style(), [Product]
                ):
                    cursor.execute(statement)

        self.stdout.write(
            self.style.SUCCESS(f"Seeded {len(products)} products.")
        )
