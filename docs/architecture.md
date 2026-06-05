# Architecture du prototype

Flux general :

1. L'utilisateur pose une question dans Streamlit.
2. Le module `sql_generator.py` transforme la question en requete SQL.
3. Le module `sql_validator.py` verifie que la requete est securisee.
4. Le module `query_executor.py` execute la requete dans PostgreSQL.
5. Les resultats sont affiches dans l'interface.
6. Le module `result_interpreter.py` produit une interpretation simple.
