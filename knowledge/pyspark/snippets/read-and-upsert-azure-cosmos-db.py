"""
Read and Upsert Azure Cosmos DB

Category: dataframe
Tags: learning-spark, cosmosdb, upsert, connector
Status: collected

Reads documents with a custom query and upserts a DataFrame into Azure Cosmos DB.
"""

readConfig = {
    "Endpoint": "https://[ACCOUNT].documents.azure.com:443/",
    "Masterkey": "[MASTER KEY]",
    "Database": "[DATABASE]",
    "Collection": "[COLLECTION]",
    "SamplingRatio": "1.0",
    "schema_samplesize": "1000",
    "query_pagesize": "2147483647",
    "query_custom": query,
}
df = spark.read.format("com.microsoft.azure.cosmosdb.spark").options(**readConfig).load()

writeConfig = {**readConfig, "Upsert": "true"}
(df.write.format("com.microsoft.azure.cosmosdb.spark").options(**writeConfig).save())
