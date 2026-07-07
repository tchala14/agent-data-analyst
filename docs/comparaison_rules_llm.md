# Comparaison des modes rules et llm Gemini

Ce document compare le comportement attendu du générateur SQL déterministe (`rules`) et du générateur Gemini (`llm`). Les résultats exacts sont à compléter après test manuel dans l'interface Streamlit.

| Question | Comportement attendu en rules | Comportement attendu en llm | Force du mode rules | Force du mode llm | Limite observée |
|---|---|---|---|---|---|
| Quel est le chiffre d'affaires total ? | Peut ne pas être reconnu précisément si la formulation ne correspond pas aux règles existantes. | Peut générer une agrégation globale avec `SUM(quantity * unit_price)`. | Prévisible et stable. | Comprend mieux les variantes de formulation. | À compléter après test manuel. |
| Quels sont les 5 produits les plus vendus ? | Génère la requête prévue avec `GROUP BY product_name`, tri par quantité et `LIMIT 5`. | Devrait générer une requête équivalente selon le schéma. | Très fiable sur les questions prévues. | Peut adapter le SQL si la question est reformulée. | À compléter après test manuel. |
| Quel est le chiffre d'affaires par client ? | Génère un classement par client et pays. | Devrait générer une requête similaire avec jointures clients, commandes et lignes de commande. | Résultat déterministe. | Peut mieux gérer une demande de tri ou de métrique supplémentaire. | À compléter après test manuel. |
| Quel est le chiffre d'affaires par pays ? | Génère une agrégation par `country`. | Devrait générer une agrégation par pays. | Stable pour la démonstration. | Flexible sur les formulations comme région, pays ou zone. | À compléter après test manuel. |
| Quels clients ont généré le plus de chiffre d'affaires avec nombre de commandes et panier moyen ? | Probablement limité au chiffre d'affaires par client sans nombre de commandes ni panier moyen. | Peut produire une requête plus avancée avec `COUNT(DISTINCT order_id)` et moyenne par commande. | Évite les hallucinations et reste simple. | Meilleur potentiel sur les questions avancées. | À compléter après test manuel. |

## Synthèse

- Le mode `rules` est recommandé pour une démonstration stable des questions prévues.
- Le mode `llm` est recommandé pour montrer la flexibilité de Gemini sur des formulations plus variées ou plus avancées.
- Dans tous les cas, la validation SQL reste obligatoire avant exécution.
- Si Gemini échoue et que le fallback est autorisé, `source_reelle` devient `rules_fallback`.
