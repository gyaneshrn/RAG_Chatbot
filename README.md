# RAG_Chatbot

## Zilliz Cloud

The ingestion pipeline uses the `pymilvus` client to create and update a
collection in Zilliz Cloud. Add the cluster connection details to your local
`.env` file:

```env
ZILLIZ_URI=https://<your-cluster-endpoint>
ZILLIZ_TOKEN=<your-zilliz-api-key>
ZILLIZ_COLLECTION=enterprise_rag
```

The collection is created automatically on first ingestion using the active
embedding model's vector dimension. Use `--wipe` with the ingestion command to
drop and recreate it.

## Portkey Gateway

The response-generation node uses Portkey. Add a Portkey API key to your local
`.env` file before calling the responder:

```env
PORTKEY_API_KEY=<your-portkey-api-key>
```

The client is initialized lazily, so ingestion and editor imports do not require
this key. A responder call reports a clear configuration error if it is missing.