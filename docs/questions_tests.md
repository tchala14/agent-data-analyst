# Questions de test

Ce document répertorie les questions analytiques prévues pour le prototype, l'intention associée, la requête SQL attendue ou approximative, et le résultat attendu.

## 1. Quels sont les 5 produits les plus vendus ?
- Intention : Identifier les produits les plus vendus par quantité.
- Requête SQL approximative :

```sql
SELECT
    p.product_name,
    SUM(oi.quantity) AS quantite_vendue,
    SUM(oi.quantity * oi.unit_price) AS chiffre_affaires
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.product_name
ORDER BY quantite_vendue DESC
LIMIT 5;
```
- Résultat attendu :
  - 5 lignes maximum.
  - Colonnes : `product_name`, `quantite_vendue`, `chiffre_affaires`.
  - Le produit avec la plus grande quantité vendue en première ligne.

## 2. Quel est le chiffre d'affaires par mois ?
- Intention : Mesurer le revenu total par mois.
- Requête SQL approximative :

```sql
SELECT
    DATE_TRUNC('month', o.order_date)::date AS mois,
    SUM(oi.quantity * oi.unit_price) AS chiffre_affaires
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY mois
ORDER BY mois;
```
- Résultat attendu :
  - Une ligne par mois présent dans les données.
  - Colonnes : `mois`, `chiffre_affaires`.
  - Chiffre d'affaires total croissant par date.

## 3. Quel est le chiffre d'affaires par client ?
- Intention : Comparer la valeur commerciale par client.
- Requête SQL approximative :

```sql
SELECT
    c.customer_name,
    c.country,
    SUM(oi.quantity * oi.unit_price) AS chiffre_affaires
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY c.customer_name, c.country
ORDER BY chiffre_affaires DESC;
```
- Résultat attendu :
  - Une ligne par client.
  - Colonnes : `customer_name`, `country`, `chiffre_affaires`.
  - Client le plus rentable en première ligne.

## 4. Quel est le chiffre d'affaires par pays ?
- Intention : Voir la répartition géographique du chiffre d'affaires.
- Requête SQL approximative :

```sql
SELECT
    c.country,
    SUM(oi.quantity * oi.unit_price) AS chiffre_affaires
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY c.country
ORDER BY chiffre_affaires DESC;
```
- Résultat attendu :
  - Une ligne par pays présent dans les données.
  - Colonnes : `country`, `chiffre_affaires`.
  - Pays les plus rentables en haut.

## 5. Questions non comprises
- Intention : Vérifier le comportement lorsque la question n'est pas reconnue.
- Requête SQL attendue : aucune, le prototype doit renvoyer une erreur utilisateur.
- Résultat attendu :
  - Message d'erreur clair indiquant que la question n'a pas été comprise.
  - Suggestion d'exemples de questions valides.

## 6. Historique de session
- Intention : Suivre les questions posées pendant la session Streamlit.
- Résultat attendu :
  - La barre latérale affiche les questions déjà posées.
  - L'historique conserve les 10 dernières questions.
