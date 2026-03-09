import os

import psycopg2
from flask import Blueprint, request, jsonify
from flasgger import swag_from
from werkzeug.utils import secure_filename

from app.config.env_config import DB_URL
from app.config.store_config import get_search_engine_for_store
from app.engines.algolia_search import run_indexing, get_facets, perform_search_with_filters
from app.engines import ai_search, algolia_search, elastic_search

router = Blueprint('search_router', __name__)


@router.route('/search', methods=['POST'])
@swag_from({
    'tags': ['Search'],
    'description': 'Perform search across catalog using configured search engine',
    'parameters': [
        {
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'properties': {
                    'store_id': {'type': 'string'},
                    'query': {'type': 'string'},
                    'catalog': {'type': 'string'}
                },
                'required': ['store_id', 'query']
            }
        }
    ],
    'responses': {
        200: {
            'description': 'Search results',
            'schema': {
                'type': 'object',
                'properties': {
                    'engine': {'type': 'string'},
                    'results': {'type': 'array'}
                }
            }
        }
    }
})
def search():
    data = request.get_json()
    query = data.get("query", "")
    store_id = data.get("store_id", "")
    catalog = data.get("catalog", "sku")

    engine = get_search_engine_for_store(store_id)
    print(f"engine is: {engine}")

    if engine == "ai":
        return jsonify(ai_search.search_faiss(query, store_id, catalog))
    elif engine == "algolia":
        return jsonify(algolia_search.handle_search(query, store_id, catalog))
    elif engine == "elastic":
        return jsonify(elastic_search.handle_search(query))
    else:
        return jsonify({"error": "Unknown search engine"}), 400


@router.route('/navigation', methods=['GET'])
@swag_from({
    'tags': ['Facets & Navigation'],
    'description': 'Fetch facet information (navigation menu) from Algolia for a given store/catalog',
    'parameters': [
        {'name': 'store_id', 'in': 'query', 'type': 'string', 'required': True},
        {'name': 'catalog', 'in': 'query', 'type': 'string', 'required': False}
    ],
    'responses': {
        200: {
            'description': 'Facet fields returned',
            'schema': {'type': 'object'}
        }
    }
})
def navigation():
    store_id = request.args.get("store_id")
    catalog = request.args.get("catalog", "sku")
    if not store_id:
        return jsonify({"error": "store_id is required"}), 400

    engine = get_search_engine_for_store(store_id)

    if engine == "algolia":
        return jsonify(get_facets(store_id, catalog))
    else:
        return jsonify({"error": f"Facets not implemented for engine: {engine}"}), 400


@router.route('/advanced-search', methods=['POST'])
@swag_from({
    'tags': ['Search'],
    'description': 'Advanced search with filters (e.g., brand:"Nike" AND size:"L")',
    'parameters': [
        {
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'properties': {
                    'store_id': {'type': 'string'},
                    'query': {'type': 'string'},
                    'catalog': {'type': 'string'},
                    'filters': {'type': 'string'}
                },
                'required': ['store_id']
            }
        }
    ],
    'responses': {
        200: {
            'description': 'Filtered search results',
            'schema': {
                'type': 'object',
                'properties': {
                    'engine': {'type': 'string'},
                    'results': {'type': 'array'}
                }
            }
        }
    }
})
def advanced_search():
    data = request.get_json()
    store_id = data.get("store_id")
    query = data.get("query", "")
    catalog = data.get("catalog", "sku")
    filters = data.get("filters", None)

    if not store_id:
        return jsonify({"error": "store_id is required"}), 400

    engine = get_search_engine_for_store(store_id)

    if engine == "algolia":
        return jsonify(perform_search_with_filters(store_id, catalog, query, filters))
    else:
        return jsonify({"error": f"Advanced search not implemented for engine: {engine}"}), 400


@router.route("/index", methods=["POST"])
@swag_from({
    'tags': ['Indexing'],
    'description': 'Trigger full indexing of catalog data to Algolia',
    'parameters': [
        {
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'properties': {
                    'store_id': {'type': 'string'}
                },
                'required': ['store_id']
            }
        }
    ],
    'responses': {
        200: {
            'description': 'Indexing progress report',
            'schema': {
                'type': 'object',
                'properties': {
                    'status': {'type': 'string'},
                    'processed': {'type': 'integer'},
                    'errored': {'type': 'integer'},
                    'total_records': {'type': 'integer'}
                }
            }
        }
    }
})
def trigger_indexing():
    data = request.get_json()
    store_id = data.get("store_id")
    engine = get_search_engine_for_store(store_id)

    if not store_id:
        return jsonify({"error": "store_id is required"}), 400

    if engine == "algolia":
        result = run_indexing(store_id=store_id, db_url=DB_URL)
    elif engine == "ai":
        from app.ai_vector.indexer import run_ai_indexing
        result = run_ai_indexing(store_id=store_id, db_url=DB_URL)
    else:
        return jsonify({"error": f"Indexing not supported for engine: {engine}"}), 400

    return jsonify(result)


@router.route('/suggestions', methods=['POST'])
@swag_from({
    'tags': ['Search'],
    'description': 'Type-ahead product suggestions based on user input',
    'parameters': [
        {
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'properties': {
                    'store_id': {'type': 'string'},
                    'query': {'type': 'string'}
                },
                'required': ['query']
            }
        }
    ],
    'responses': {
        200: {
            'description': 'Suggestions list',
            'schema': {
                'type': 'object',
                'properties': {
                    'engine': {'type': 'string'},
                    'suggestions': {'type': 'array', 'items': {'type': 'string'}}
                }
            }
        }
    }
})
def suggestions():
    data = request.get_json()
    prefix = data.get("query", "")
    store_id = data.get("store_id", "store1")

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()
    cur.execute("""
        SELECT DISTINCT name FROM publishing.products
        WHERE is_head = TRUE AND LOWER(name) LIKE %s
        LIMIT 10
    """, (f"{prefix.lower()}%",))

    suggestions = [row[0] for row in cur.fetchall()]
    return jsonify({"engine": "SearchIQ", "suggestions": suggestions})


@router.route('/facets', methods=['POST'])
@swag_from({
    'tags': ['Facets & Navigation'],
    'description': 'Return available facet values from SKUs (size/color/etc)',
    'parameters': [
        {
            'name': 'body',
            'in': 'body',
            'required': False,
            'schema': {
                'type': 'object',
                'properties': {
                    'store_id': {'type': 'string'}
                }
            }
        }
    ],
    'responses': {
        200: {
            'description': 'Facet options',
            'schema': {
                'type': 'object',
                'properties': {
                    'engine': {'type': 'string'},
                    'facets': {
                        'type': 'object',
                        'properties': {
                            'size': {'type': 'array', 'items': {'type': 'string'}},
                            'color': {'type': 'array', 'items': {'type': 'string'}}
                        }
                    }
                }
            }
        }
    }
})
def facets():
    data = request.get_json()
    store_id = data.get("store_id", "store1")

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()
    cur.execute("""
        SELECT DISTINCT dynamic_attributes->>'size', dynamic_attributes->>'color'
        FROM publishing.skus
        WHERE is_head = TRUE
        LIMIT 500
    """)
    rows = cur.fetchall()
    sizes = set()
    colors = set()
    for size, color in rows:
        if size: sizes.add(size)
        if color: colors.add(color)

    return jsonify({
        "engine": "SearchIQ",
        "facets": {
            "size": list(sizes),
            "color": list(colors)
        }
    })


@router.route('/voice-search', methods=['POST'])
def voice_search():
    if 'audio' not in request.files:
        return jsonify({"error": "No audio file provided"}), 400

    audio_file = request.files['audio']
    store_id = request.form.get("store_id", "store1")
    catalog = request.form.get("catalog", "sku")

    from app.engines.ai_search import handle_voice_search
    result = handle_voice_search(audio_file, store_id=store_id, catalog=catalog)

    return jsonify(result)


from app.learning.trainer import train_reranker
from app.learning.reranker import rerank_results


@router.route("/train-reranker", methods=["POST"])
def train_model():
    result = train_reranker()
    return jsonify(result)


@router.route("/rerank-search", methods=["POST"])
def rerank_search():
    data = request.get_json()
    query = data.get("query")
    hits = data.get("results", [])
    reranked = rerank_results(query, hits)
    return jsonify({"results": reranked})
