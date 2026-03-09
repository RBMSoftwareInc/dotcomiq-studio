# queries_config.py

ENRICHED_SKU_QUERY = """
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
GROUP BY skus.id, products.name, products.description, catalogs.name, categories.name,
         skus.dynamic_attributes, products.dynamic_attributes,
         categories.dynamic_attributes, catalogs.dynamic_attributes
"""
