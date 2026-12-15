import os
from databricks import sql

try:
    with sql.connect(
        server_hostname=os.environ["DATABRICKS_SERVER_HOSTNAME"],
        http_path=os.environ["DATABRICKS_HTTP_PATH"],
        auth_type="databricks-oauth"
    ) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_catalog(), current_schema()")
            result = cursor.fetchone()
            print("Databricks OAuth connection successful!")
            print("Catalog:", result[0])
            print("Schema:", result[1])

except Exception as error:
    print("Connection failed:", error)
