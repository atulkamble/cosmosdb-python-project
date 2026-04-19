# Quickstart - Azure Cosmos DB for NoSQL - Python

Sample Python Flask web application using Azure Cosmos DB for NoSQL.

| Task | Link |
| --- | --- |
| Downloaded latest source code | <https://github.com/azurecosmosdb/quickstart-nosql-python/releases/latest/download/project.zip> |
| Open in GitHub Codespaces | <https://codespaces.new/AzureCosmosDB/quickstart-nosql-python?template=true&quickstart=1> |

## Prerequisites

- Azure CLI installed
- Docker Desktop installed
- Python 3.x

## Azure Setup

1. Create a resource group:

    ```shell
    az group create --name myResourceGroup --location westus2
    ```

2. Create an Azure Cosmos DB account:

    ```shell
    az cosmosdb create \
      --name mycosmosdbatul123 \
      --resource-group myResourceGroup \
      --kind GlobalDocumentDB \
      --locations regionName=westus2 failoverPriority=0 isZoneRedundant=False
    ```

## Run this

1. Replace the credentials in **cosmos.py** with your Azure Cosmos DB for NoSQL account's credentials.

1. Start the application:

    ```shell
    pip install -r requirements.txt
    python app.py
    ```

## Docker

1. Build the Docker image:

    ```shell
    docker buildx build -t atuljkamble/cosmosapp --load .
    ```

2. Verify the image:

    ```shell
    docker images
    ```

3. Run the container:

    ```shell
    docker run -d -p 8000:8000 atuljkamble/cosmosapp
    ```

4. Open the app in your browser:

    ```
    http://localhost:8000
    ```
