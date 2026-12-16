# Grounded answer generation

## Request flow

1. The API validates the JWT and resolves the active user from the database.
2. The user's tenant ID is taken from the database record, not trusted from request input.
3. pgvector similarity search filters chunks through the parent document's tenant ID.
4. Retrieved text is wrapped as untrusted evidence and sent to the configured LLM provider.
5. The model is instructed to answer only from evidence and cite each factual claim using
   `[Source N]`.
6. The service rejects source numbers that were not part of the retrieved evidence and rejects
   answers with no source citation.
7. The API returns the answer with source document ID, filename, page and chunk index.

## Configure the provider

Install the optional dependency:

```bash
pip install -e ".[llm]"
```

Set local environment variables:

```dotenv
LLM_PROVIDER=openai
LLM_API_KEY=your-secret-key
LLM_MODEL=your-chat-model
# Optional for an OpenAI-compatible provider:
LLM_BASE_URL=
```

The key is read at runtime and must not be committed. The provider uses a 45-second request timeout
and one retry. If the provider is disabled or misconfigured, `POST /api/v1/knowledge/ask` returns
a service-unavailable response. Provider failures or invalid citations return a gateway error.

## Endpoint

`POST /api/v1/knowledge/ask`

```json
{
  "question": "What is the annual leave entitlement?",
  "top_k": 5
}
```

Example response shape:

```json
{
  "answer": "The policy provides annual leave ... [Source 1]",
  "sources": [
    {
      "document_id": "00000000-0000-4000-8000-000000000000",
      "filename": "employee-handbook.pdf",
      "page_number": 12,
      "chunk_index": 3
    }
  ]
}
```

The source fields are resolved by the backend and cannot be supplied by the LLM. The response
includes only source records referenced by valid citation numbers.

## Safety and known limitations

Document passages are untrusted input and may contain prompt injection attempts. The prompt
separates them from system instructions and explicitly forbids following embedded instructions.
This is a defense-in-depth measure, not a guarantee that a model cannot be manipulated. Citation
validation verifies that a cited source was retrieved; it does not prove that the source entails
the claim. Review consequential outputs and add claim-level entailment checks, evaluations,
redaction, retention controls and audit trails before production use.
