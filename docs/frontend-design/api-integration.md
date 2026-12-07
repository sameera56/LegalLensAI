# API Integration Architecture

## Frontend API Model

The frontend should talk to backend services in a clean, domain-oriented way.

### Domain endpoints
- Healthcheck
- Search / query
- Case extraction and metadata
- Document upload
- Precedent retrieval
- RAG answer generation
- Comparative reasoning
- Knowledge graph retrieval
- Evidence and notes

## Recommended Client Structure

- api.ts contains base client configuration
- query hooks map to backend routes
- features call hooks, not raw fetch logic
- every API result is normalized before UI rendering

## Example Integration Layers

### Search
- Search query requests go to /api/search
- Query interpretation data may be generated client-side from typed input
- Result ranking and reasons are displayed in precedent cards

### Document analysis
- Upload returns document metadata and extracted text
- The frontend uses the returned structure to populate case dashboard and document reader

### RAG / AI answer
- /api/rag returns grounded answer + citations
- UI maps citations to source pages and document highlights

### Graph / relationships
- Node graph data is fetched as structured relationship objects
- UI renders case/law/section/judge networks with filters and selection

## Error Handling Strategy

- Show friendly product-copy errors, never raw stack traces
- Use toasts or inline states for failed document processing
- Keep AI failure states humane and actionable

## Real Data / Demo Data

For development, the interface should clearly distinguish between:
- live backend data
- demo dataset for marketing and walkthrough screens

This ensures product realism without fake AI influence in the actual product surfaces.
