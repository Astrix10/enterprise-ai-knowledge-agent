# Initial threat model

| Threat | Initial mitigation / required control |
| --- | --- |
| Unauthorized document disclosure | Enforce access scope before retrieval context reaches the model |
| Malicious upload | Restrict file types and sizes; parse in isolated, resource-limited workers |
| Prompt injection in documents | Treat retrieved text as untrusted data, not instructions |
| API key leakage | Environment/secret manager only; redact logs |
| Cross-user data exposure | Include tenant/user scope in every document and chunk query |
| Oversized or malformed files | Validate size, parser limits and processing time |
| Hallucinated citations | Build citations from retrieved chunk metadata, never model-invented URLs |

This document records design controls. It is not a claim that all listed controls are already enforced in the current prototype.
