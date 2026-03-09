from elasticsearch import Elasticsearch

es = Elasticsearch("http://localhost:9200")  # adjust if needed

DEFAULT_FACETS = [
    "category_name.keyword",
    "sku_attributes.color.keyword",
    "sku_attributes.size.keyword",
    "sku_attributes.brand.keyword",
    "sku_attributes.gender.keyword"
]


def handle_search(query, store_id="default", catalog="sku"):
    index_name = f"{store_id}_{catalog}"

    body = {
        "query": {
            "multi_match": {
                "query": query,
                "fields": ["product_name", "category_name", "sku_attributes.*"]
            }
        }
    }

    try:
        res = es.search(index=index_name, body=body)
        hits = [hit["_source"] for hit in res["hits"]["hits"]]
        return {"engine": "Elasticsearch", "results": hits}
    except Exception as e:
        return {"error": str(e), "engine": "Elasticsearch"}


def get_facets(store_id, catalog="sku"):
    index_name = f"{store_id}_{catalog}"

    aggs = {field.split(".")[0]: {"terms": {"field": field}} for field in DEFAULT_FACETS}

    body = {
        "size": 0,
        "aggs": aggs
    }

    try:
        res = es.search(index=index_name, body=body)
        facets = {
            k: {bucket["key"]: bucket["doc_count"] for bucket in v["buckets"]}
            for k, v in res["aggregations"].items()
        }
        return {
            "engine": "Elasticsearch",
            "index": index_name,
            "facets": facets
        }
    except Exception as e:
        return {"error": str(e), "engine": "Elasticsearch"}


def perform_search_with_filters(store_id, catalog="sku", query="", filters=None):
    index_name = f"{store_id}_{catalog}"

    must_clauses = [
        {"multi_match": {"query": query, "fields": ["product_name", "category_name", "sku_attributes.*"]}}
    ]

    if filters:
        for f in filters:
            field = f["field"]
            value = f["value"]
            must_clauses.append({"term": {field: value}})

    body = {
        "query": {
            "bool": {
                "must": must_clauses
            }
        }
    }

    try:
        res = es.search(index=index_name, body=body)
        hits = [hit["_source"] for hit in res["hits"]["hits"]]
        return {
            "engine": "Elasticsearch",
            "index": index_name,
            "query": query,
            "results": hits,
            "nbHits": res["hits"]["total"]["value"]
        }
    except Exception as e:
        return {"error": str(e), "engine": "Elasticsearch"}
