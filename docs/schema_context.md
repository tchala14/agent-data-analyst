# Contexte de schéma pour la génération SQL

Ce document décrit la structure de la base de données utilisée par le prototype. Il sert de référence pour l'intégration future d'un moteur de génération SQL basé sur un modèle LLM.

## Tables principales

### categories
- `category_id` (PK)
- `category_name`

### customers
- `customer_id` (PK)
- `customer_name`
- `country`
- `city`

### products
- `product_id` (PK)
- `product_name`
- `category_id` (FK -> categories.category_id)
- `unit_price`

### orders
- `order_id` (PK)
- `customer_id` (FK -> customers.customer_id)
- `order_date`

### order_items
- `order_item_id` (PK)
- `order_id` (FK -> orders.order_id)
- `product_id` (FK -> products.product_id)
- `quantity`
- `unit_price`

## Relations importantes

- `orders.customer_id` relie `orders` à `customers`
- `order_items.order_id` relie `order_items` à `orders`
- `order_items.product_id` relie `order_items` à `products`
- `products.category_id` relie `products` à `categories`

## Colonnes clés pour l'analyse

- `order_items.quantity`
- `order_items.unit_price`
- `orders.order_date`
- `customers.country`
- `products.product_name`
- `categories.category_name`

## Notes pour l'intégration LLM

- Le module LLM doit recevoir le contexte de schéma et la question.
- Le modèle doit générer uniquement des requêtes `SELECT`.
- Les noms de tables et colonnes doivent correspondre à la base de données PostgreSQL du prototype.
- Le mode LLM reste optionnel : si la génération échoue, le module actuel de règles doit prendre le relais.
