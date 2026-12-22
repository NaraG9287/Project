BEGIN;

WITH seed_categories(name, ordinal) AS (
    VALUES
        ('상의', 1),
        ('하의', 2),
        ('아우터', 3),
        ('원피스/세트', 4),
        ('액세서리', 5),
        ('가방', 6),
        ('신발', 7)
),
next_category_id AS (
    SELECT COALESCE(MAX(id), 0) AS max_id
    FROM categories
),
inserted_categories AS (
    INSERT INTO categories (id, name, parent_id)
    SELECT next_category_id.max_id + seed_categories.ordinal,
           seed_categories.name,
           NULL
    FROM seed_categories
    CROSS JOIN next_category_id
    RETURNING id, name
),
seed_products(category_name, name, price, sale_price, thumbnail_url) AS (
    VALUES
        (
            '상의',
            '베이직 크롭 티셔츠',
            29900,
            19900,
            'https://picsum.photos/seed/vibe-basic-crop-tee/600/750'
        ),
        (
            '하의',
            '와이드 데님 팬츠',
            39900,
            NULL,
            'https://picsum.photos/seed/vibe-wide-denim/600/750'
        ),
        (
            '아우터',
            '오버핏 코튼 자켓',
            59900,
            NULL,
            'https://picsum.photos/seed/vibe-cotton-jacket/600/750'
        ),
        (
            '원피스/세트',
            '플로럴 미디 원피스',
            45900,
            NULL,
            'https://picsum.photos/seed/vibe-floral-midi-dress/600/750'
        )
),
inserted_products AS (
    INSERT INTO products (
        category_id,
        name,
        price,
        sale_price,
        is_featured,
        thumbnail_url
    )
    SELECT inserted_categories.id,
           seed_products.name,
           seed_products.price,
           seed_products.sale_price,
           TRUE,
           seed_products.thumbnail_url
    FROM seed_products
    JOIN inserted_categories
      ON inserted_categories.name = seed_products.category_name
    RETURNING id, name
)
INSERT INTO product_options (
    product_id,
    color,
    size,
    stock,
    additional_price
)
SELECT inserted_products.id,
       option_values.color,
       option_values.size,
       10,
       0
FROM inserted_products
CROSS JOIN (
    VALUES
        ('블랙', 'S'),
        ('블랙', 'M'),
        ('블랙', 'L'),
        ('화이트', 'S'),
        ('화이트', 'M'),
        ('화이트', 'L'),
        ('베이지', 'S'),
        ('베이지', 'M'),
        ('베이지', 'L')
) AS option_values(color, size)
WHERE inserted_products.name = '베이직 크롭 티셔츠';

COMMIT;
