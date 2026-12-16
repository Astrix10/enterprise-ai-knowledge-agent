# Document ingestion design

## Implemented building blocks

- Format validation and text extraction for PDF and DOCX byte streams.
- Page-aware extraction metadata for PDFs; DOCX text is currently represented as one logical section.
- Deterministic character chunking with configurable overlap.
- An embedding-provider protocol and a deterministic development-only adapter.

## Not yet implemented

The HTTP upload endpoint, durable original-file storage, database persistence, background processing, OCR, production embedding provider, and retry/dead-letter handling remain planned. The deterministic development embedder is not semantically meaningful and must not be used for quality claims.

## Processing contract

An ingestion job should retain the original document identity, uploader, authorization scope, page number and chunk index. Parsing errors must be visible as failed jobs, not silently converted to empty successful documents.
