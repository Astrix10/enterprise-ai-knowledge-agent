# Frontend application

React + TypeScript single-page application for the Enterprise AI Knowledge Agent.

## Requirements

- Node.js 20+
- npm

## Local setup

From the repository root:

```bash
cd frontend
npm install
npm run dev
```

Vite serves the interface at `http://127.0.0.1:5173`.

## Validation

```bash
npm run typecheck
npm run build
```

## Current scope

The current screen is an explicitly labelled UI foundation. The question form does not yet call a backend endpoint, and the source cards contain illustrative sample data. Authentication, document upload, query submission and live citations are planned for subsequent increments.
