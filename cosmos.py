from dotenv import load_dotenv

from azure.cosmos import CosmosClient
from azure.cosmos.exceptions import CosmosResourceNotFoundError
from azure.identity import DefaultAzureCredential

import json
import os
import uuid

load_dotenv()

_client = None


def _get_container():
    global _client
    if _client is None:
        conn_str = os.getenv("COSMOS_CONNECTION_STRING")
        if not conn_str:
            raise ValueError("COSMOS_CONNECTION_STRING environment variable is required")
        _client = CosmosClient.from_connection_string(conn_str)
    db_name = os.getenv("CONFIGURATION__AZURECOSMOSDB__DATABASENAME", "cosmicworks")
    container_name = os.getenv("CONFIGURATION__AZURECOSMOSDB__CONTAINERNAME", "products")
    database = _client.get_database_client(db_name)
    return database.get_container_client(container_name)


def create_item(data):
    container = _get_container()
    if "id" not in data or not data["id"]:
        data["id"] = str(uuid.uuid4())
    created = container.upsert_item(data)
    return created


def read_item(item_id, partition_key):
    container = _get_container()
    try:
        item = container.read_item(item=item_id, partition_key=partition_key)
        return item
    except CosmosResourceNotFoundError:
        return None


def update_item(data):
    container = _get_container()
    updated = container.upsert_item(data)
    return updated


def delete_item(item_id, partition_key):
    container = _get_container()
    try:
        container.delete_item(item=item_id, partition_key=partition_key)
        return True
    except CosmosResourceNotFoundError:
        return False


def list_items(category=None):
    container = _get_container()
    if category:
        query = "SELECT * FROM products p WHERE p.category = @category"
        params = [dict(name="@category", value=category)]
        results = container.query_items(query=query, parameters=params, enable_cross_partition_query=False)
    else:
        query = "SELECT * FROM products p"
        results = container.query_items(query=query, enable_cross_partition_query=True)
    return [item for item in results]


def getLastRequestCharge(c):
    return c.client_connection.last_response_headers["x-ms-request-charge"]


def runDemo(writeOutput):
    container = _get_container()

    writeOutput(f"Get container:\t{container.id}")

    new_item = {
        "id": "aaaaaaaa-0000-1111-2222-bbbbbbbbbbbb",
        "category": "gear-surf-surfboards",
        "name": "Yamba Surfboard",
        "quantity": 12,
        "sale": False,
    }
    created_item = container.upsert_item(new_item)

    writeOutput(f"Upserted item:\t{created_item}")
    writeOutput("Request charge:\t" f"{getLastRequestCharge(container)}")

    new_item = {
        "id": "bbbbbbbb-1111-2222-3333-cccccccccccc",
        "category": "gear-surf-surfboards",
        "name": "Kiama Classic Surfboard",
        "quantity": 4,
        "sale": True,
    }
    created_item = container.upsert_item(new_item)
    writeOutput(f"Upserted item:\t{created_item}")
    writeOutput(f"Request charge:\t{getLastRequestCharge(container)}")

    existing_item = container.read_item(
        item="aaaaaaaa-0000-1111-2222-bbbbbbbbbbbb",
        partition_key="gear-surf-surfboards",
    )

    writeOutput(f"Read item id:\t{existing_item['id']}")
    writeOutput(f"Read item:\t{existing_item}")
    writeOutput(f"Request charge:\t{getLastRequestCharge(container)}")

    queryText = "SELECT * FROM products p WHERE p.category = @category"
    results = container.query_items(
        query=queryText,
        parameters=[
            dict(
                name="@category",
                value="gear-surf-surfboards",
            )
        ],
        enable_cross_partition_query=False,
    )

    items = [item for item in results]
    output = json.dumps(items, indent=True)

    writeOutput("Found items: ")
    writeOutput(output, isCode=True)
