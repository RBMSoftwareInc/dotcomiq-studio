# dotComIQ Studio — Backend

Flask API for CMS catalog, projects, layout, and storefront.

## API documentation (Swagger UI)

With the server running, open **http://localhost:5000/apidocs** for interactive API documentation (Flasgger/Swagger UI). All CMS and project lifecycle endpoints are documented with request/response schemas.

## CMS project lifecycle

- **Projects**: create, update, delete; list assets, logs.
- **Assets**: add catalog entity (catalog/category/product/sku) to a project; remove asset.
- **Lock/Unlock**: lock an asset in a project; unlock by lock_id or (project_id, entity_type, entity_id).
- **Publish**: publish all catalog entities in a project (catalog, category, product status → published).

## Run

```bash
pip install -r requirements.txt
# Set DB etc. in config; then:
python -m flask run
# or
python app.py
```
