import psycopg2
from algoliasearch.search.client import SearchClientSync

from app.config.queries_config import ENRICHED_SKU_QUERY
from app.config.store_config import STORE_CATALOG_MAP

ALGOLIA_APP_ID = 'UKJEFB7AF3'
ALGOLIA_API_KEY = 'c71c4c4efa5347f4a4472df2a2de6ce0'
ALGOLIA_API_READ_KEY = '6a3657821a022612ce4d9cd4b1861061'

client = SearchClientSync(ALGOLIA_APP_ID, ALGOLIA_API_KEY)


def handle_search(query: str, store_id: str = "default", catalog_name: str = "catalog"):
    try:
        index_name = f"{store_id}_{catalog_name}"
        index = client.browse(index_name)  # ✅ Correct usage
        res = index.search(query)
        return {
            "engine": "Algolia",
            "index": index_name,
            "query": query,
            "results": res.get("hits", []),
            "nbHits": res.get("nbHits", 0),
            "processingTimeMS": res.get("processingTimeMS", None)
        }
    except Exception as e:
        return {
            "engine": "Algolia",
            "error": str(e),
            "query": query,
            "index": index_name
        }


def slugify(text):
    return text.lower().replace("&", "and").replace(" ", "_").replace("__", "_")


def run_indexing(store_id: str, db_url: str):
    from psycopg2.extras import RealDictCursor

    report = {
        "store_id": store_id,
        "catalog_id": None,
        "catalog_name": None,
        "index_name": None,
        "total_records": 0,
        "processed": 0,
        "errored": 0,
        "errors": [],
        "status": "in_progress"
    }

    try:
        catalog_info = STORE_CATALOG_MAP.get(store_id)
        if not catalog_info:
            raise Exception(f"No catalog mapping found for store_id: {store_id}")

        catalog_id = catalog_info["id"]
        catalog_name = catalog_info["name"]
        catalog_slug = slugify(catalog_name)
        index_name = f"{store_id}_{catalog_slug}"

        report["catalog_id"] = catalog_id
        report["catalog_name"] = catalog_name
        report["index_name"] = index_name

        conn = psycopg2.connect(db_url)
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        enriched_query = f"""
        SELECT
            skus.id AS sku_id,
            skus.sku_code,
            skus.price,
            skus.stock,
            skus.dynamic_attributes AS sku_attributes,
            products.name AS product_name,
            products.description AS product_description,
            products.dynamic_attributes AS product_attributes,
            categories.name AS category_name,
            categories.dynamic_attributes AS category_attributes,
            catalogs.name AS catalog_name,
            catalogs.dynamic_attributes AS catalog_attributes,
            COALESCE(json_agg(json_build_object('url', images.url, 'alt_text', images.alt_text))
                    FILTER (WHERE images.url IS NOT NULL), '[]') AS images
        FROM publishing.skus skus
        JOIN publishing.products products ON skus.product_id = products.id
        JOIN publishing.categories categories ON products.category_id = categories.id
        JOIN publishing.catalogs catalogs ON categories.catalog_id = catalogs.id
        LEFT JOIN publishing.images images ON images.sku_id = skus.id
        WHERE skus.is_head = TRUE AND products.is_head = TRUE
          AND categories.is_head = TRUE AND catalogs.is_head = TRUE
          AND catalogs.id = {catalog_id}
        GROUP BY skus.id, products.name, products.description, catalogs.name, categories.name,
                skus.dynamic_attributes, products.dynamic_attributes,
                categories.dynamic_attributes, catalogs.dynamic_attributes
        """

        cursor.execute(enriched_query)
        rows = cursor.fetchall()

        report["total_records"] = len(rows)

        for i, row in enumerate(rows):
            try:
                row["objectID"] = str(row["sku_id"])
                row["index_name"] = index_name  # optional
            except Exception as e:
                report["errored"] += 1
                report["errors"].append({"index": i, "error": str(e)})

        if rows:
            upload_to_algolia(index_name, rows)
            report["processed"] = len(rows)

        cursor.close()
        conn.close()
        report["status"] = "completed"

    except Exception as e:
        report["status"] = "failed"
        report["errors"].append({"fatal": str(e)})

    return report


def upload_to_algolia(index_name: str, records: list):
    print(f"📤 Uploading {len(records)} records to: {index_name}")
    client.save_objects(index_name, records)
    print(f"✅ Uploaded to {index_name}")


DEFAULT_FACETS = [
    "category_name",
    "sku_attributes.color",
    "sku_attributes.size",
    "sku_attributes.brand",
    "sku_attributes.gender"
]


def get_facets(store_id, catalog):
    index_name = f"{store_id}_{catalog}"
    try:
        res = client.browse(index_name).search("", {
            "facets": DEFAULT_FACETS,
            "maxValuesPerFacet": 100
        })
        return {
            "engine": "Algolia",
            "index": index_name,
            "facets": res.get("facets", {}),
            "nbHits": res.get("nbHits", 0)
        }
    except Exception as e:
        return {"error": str(e), "index": index_name}


def perform_search_with_filters(store_id, catalog, query, filters=None):
    index_name = f"{store_id}_{catalog}"
    try:
        options = {
            "facets": DEFAULT_FACETS,
            "hitsPerPage": 20
        }
        if filters:
            options["filters"] = filters

        res = client.browse(index_name).search(query, options)
        return {
            "engine": "Algolia",
            "index": index_name,
            "query": query,
            "results": res.get("hits", []),
            "nbHits": res.get("nbHits", 0),
            "facets": res.get("facets", {}),
            "processingTimeMS": res.get("processingTimeMS")
        }
    except Exception as e:
        return {"error": str(e), "index": index_name}
