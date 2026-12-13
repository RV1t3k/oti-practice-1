set -eu
superset db upgrade
superset fab create-admin --username admin --password local_demo_only \
    --firstname Viktor --lastname Rybakov --email student@example.local
superset init
superset set-database-uri --database_name Lakehouse --uri trino://student@trino:8080/lakehouse
exec gunicorn --bind 0.0.0.0:8088 --workers 2 --timeout 120 'superset.app:create_app()'
