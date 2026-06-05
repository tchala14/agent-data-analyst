-- Base de donnees simple de ventes pour tester le prototype.
-- Ce script est execute automatiquement au premier lancement du conteneur PostgreSQL.

DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS categories;

CREATE TABLE categories (
    category_id SERIAL PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL
);

CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    customer_name VARCHAR(150) NOT NULL,
    country VARCHAR(100) NOT NULL,
    city VARCHAR(100) NOT NULL
);

CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    product_name VARCHAR(150) NOT NULL,
    category_id INTEGER NOT NULL REFERENCES categories(category_id),
    unit_price NUMERIC(10,2) NOT NULL
);

CREATE TABLE orders (
    order_id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    order_date DATE NOT NULL
);

CREATE TABLE order_items (
    order_item_id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(order_id),
    product_id INTEGER NOT NULL REFERENCES products(product_id),
    quantity INTEGER NOT NULL,
    unit_price NUMERIC(10,2) NOT NULL
);

INSERT INTO categories (category_name) VALUES
('Ordinateurs'), ('Accessoires'), ('Logiciels'), ('Services');

INSERT INTO customers (customer_name, country, city) VALUES
('Alpha Inc.', 'Canada', 'Montreal'),
('Nordik SARL', 'Canada', 'Saguenay'),
('Caribe Trading', 'Haiti', 'Port-au-Prince'),
('TechVision', 'France', 'Paris'),
('DataPlus', 'Canada', 'Quebec');

INSERT INTO products (product_name, category_id, unit_price) VALUES
('Laptop Pro 14', 1, 1450.00),
('Laptop Air 13', 1, 1100.00),
('Souris sans fil', 2, 35.00),
('Clavier mecanique', 2, 90.00),
('Licence BI Starter', 3, 300.00),
('Support analytique', 4, 600.00);

INSERT INTO orders (customer_id, order_date) VALUES
(1, '2026-01-15'), (2, '2026-01-20'), (3, '2026-02-05'),
(1, '2026-02-18'), (4, '2026-03-10'), (5, '2026-03-15'),
(2, '2026-04-03'), (3, '2026-04-21'), (5, '2026-05-02'),
(1, '2026-05-11');

INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
(1, 1, 2, 1450.00),
(1, 3, 5, 35.00),
(2, 2, 1, 1100.00),
(2, 4, 2, 90.00),
(3, 5, 4, 300.00),
(4, 6, 1, 600.00),
(4, 1, 1, 1450.00),
(5, 2, 3, 1100.00),
(6, 3, 10, 35.00),
(6, 4, 5, 90.00),
(7, 6, 2, 600.00),
(8, 5, 6, 300.00),
(9, 1, 1, 1450.00),
(9, 2, 1, 1100.00),
(10, 3, 20, 35.00);
