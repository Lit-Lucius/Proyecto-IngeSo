import csv
from pathlib import Path
from django.db import transaction
from django.core.exceptions import ObjectDoesNotExist


from aplicacion.models import (
    Cuisine, Restaurant, AccessibilityFeature, RestaurantAccessibilityReport
)

BASE = Path("data/fixtures")

# Helpers
def to_float(v):
    try:
        return float(v)
    except (ValueError, TypeError):
        return None

def to_int(v, default = None):
    try:
        return int(v)
    except (ValueError, TypeError):
        return default

def norm_str(v):
    if v is None: return ""
    return str(v).strip()

def csv_rows(path):
    with open(path, encoding = "utf-8") as f:
        for row in csv.DictReader(f):
            yield {k: v.strip() if isinstance(v, str) else v for k, v in row.items()}

def file_exists(name):
    return (BASE / name).exists()

@transaction.atomic
def load_cuisines():
    path = BASE / "cuisines.csv"
    if not path.exists():
        print("Not found:", path)
        return
    created, updated = 0, 0
    for r in csv_rows(path):
        obj, was_created = Cuisine.objects.update_or_create(
            id = to_int(r["id"]),
            defaults = {"name": norm_str(r["name"])},
        )
        created += was_created
        updated += (0 if was_created else 1)
    print(f"Cuisines: created = {created}, updated = {updated}, total = {Cuisine.objects.count()}")

@transaction.atomic
def load_restaurants():
    path = BASE / "restaurants.csv"
    if not path.exists():
        print("Not found:", path)
        return
    created, updated = 0, 0
    missing_cuisines = []
    for r in csv_rows(path):
        rid = to_int(r["id"])
        cid = to_int(r.get("cuisine_id"))
        # validar FK principal (cuisine_id como cocina "principal")
        cuisine = None
        if cid:
            try:
                cuisine = Cuisine.objects.get(id = cid)
            except ObjectDoesNotExist:
                missing_cuisines.append(cid)

        obj, was_created = Restaurant.objects.update_or_create(
            id = rid,
            defaults = dict(
                name = norm_str(r["name"]),
                address = norm_str(r["address"]),
                lat = to_float(r["lat"]),
                lon = to_float(r["lon"]),
                price = to_int(r["price"]),
                url = norm_str(r["url"]) or None,
                avg_rating = to_float(r.get("avg_rating", 0)) or 0.0,
                review_count = to_int(r.get("review_count", 0), 0) or 0,
            ),
        )
        # asegurar que la cocina principal figure en el M2M (si existe)
        if cuisine:
            obj.cuisines.add(cuisine)

        created += was_created
        updated += (0 if was_created else 1)

    if missing_cuisines:
        print(f"Warning: there's {len(set(missing_cuisines))} cuisines missing referenced in restaurants.csv:", sorted(set(missing_cuisines)))
    print(f"Restaurants: created = {created}, updated = {updated}, total = {Restaurant.objects.count()}")

@transaction.atomic
def load_restaurant_cuisine():
    path = BASE / "restaurant_cuisine.csv"
    if not path.exists():
        print("Not fond:", path); return
    attached, missing = 0, 0
    for r in csv_rows(path):
        rid = to_int(r["restaurant_id"])
        cid = to_int(r["cuisine_id"])
        try:
            rest = Restaurant.objects.get(id = rid)
            cuis = Cuisine.objects.get(id = cid)
        except ObjectDoesNotExist:
            missing += 1
            continue
        rest.cuisines.add(cuis)
        attached += 1
    print(f"Restaurant–Cuisine: attached = {attached}, skipped_missing = {missing}")

@transaction.atomic
def load_accessibility_features():
    path = BASE / "accessibility_features.csv"
    if not path.exists():
        print("Not found:", path)
        return
    created, updated = 0, 0
    for r in csv_rows(path):
        obj, was_created = AccessibilityFeature.objects.update_or_create(
            id = to_int(r["id"]),
            defaults = dict(
                code = norm_str(r["code"]),
                name = norm_str(r["name"]),
            )
        )
        created += was_created
        updated += (0 if was_created else 1)
    print(f"AccessibilityFeatures: created = {created}, updated = {updated}, total = {AccessibilityFeature.objects.count()}")

@transaction.atomic
def load_restaurant_accessibility_reports_if_any():
    """
    Carga reportes de accesibilidad si existe restaurant_accessibility_reports.csv
    Estructura esperada:
    id,restaurant_id,feature_id,source_type,status,notes,photo_id,created_by
    """
    name = "restaurant_accessibility_reports.csv"
    if not file_exists(name):
        print("Not found:", BASE / name); return

    created, updated, skipped = 0, 0, 0
    for r in csv_rows(BASE / name):
        rid = to_int(r["restaurant_id"])
        fid = to_int(r["feature_id"])
        try:
            rest = Restaurant.objects.get(id=rid)
            feat = AccessibilityFeature.objects.get(id=fid)
        except ObjectDoesNotExist:
            skipped += 1
            continue

        obj, was_created = RestaurantAccessibilityReport.objects.update_or_create(
            id = to_int(r["id"]),
            defaults = dict(
                restaurant = rest,
                feature = feat,
                source_type = norm_str(r.get("source_type") or "user"),
                status = norm_str(r.get("status") or "pending"),
                notes = norm_str(r.get("notes") or ""),
                # photo y created_by las omitimos
            )
        )
        created += was_created
        updated += (0 if was_created else 1)
    print(f"AccessReports: created = {created}, updated = {updated}, skipped_missing_fk = {skipped}, total = {RestaurantAccessibilityReport.objects.count()}")

def main():
    load_cuisines()
    load_restaurants()
    load_restaurant_cuisine()
    load_accessibility_features()
    load_restaurant_accessibility_reports_if_any()

    # Summary
    print("Summary:")
    print(f"Cuisines: {Cuisine.objects.count()}")
    print(f"  Restaurants: {Restaurant.objects.count()}")
    print(f"  Features: {AccessibilityFeature.objects.count()}")

if __name__ == "__main__":
    main()

