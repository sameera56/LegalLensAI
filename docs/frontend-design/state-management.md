# State Management Architecture

## Recommended Stack

- React + TypeScript as UI foundation
- Zustand for lightweight app and research state
- TanStack Query for server-side API and caching
- React Router for route-level navigation

## Store Design

### app-store
- theme
- sidebar state
- command palette visibility
- active workspace section

### research-store
- active research project name
- current issue
- saved evidence
- notes
- selected precedent set

### case-store
- current case metadata
- extracted facts
- issues
- laws
- precedent list
- reasoning map
- contradictions

### ui-store
- selected graph node
- open panel state
- document selection
- highlight state

## API Caching Strategy

- Use TanStack Query for backend data: search results, precedent cards, document analysis
- Use Zustand for ephemeral UI state and local user flows
- Avoid mixing heavy global state into UI components

## Data Flow Pattern

1. User action triggers local UI state update
2. Query hook fetches or syncs server data
3. Store retains active research context
4. Components derive views from normalized state
5. Selected evidence can drive document reader and graph highlight sync

## State Principles

- State should match product workflow, not arbitrary UI toggles
- Keep document evidence and legal analysis as first-class data objects
- Avoid duplicating source-of-truth data across stores
- Maintain predictable updates for selected case / evidence / precedent relations
