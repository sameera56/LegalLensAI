# Component Architecture

## Core Principles

- Reusable and composable building blocks
- Strong separation between presentational and stateful layers
- Clear domain ownership by feature area
- Layout components support research-heavy product flows

## Proposed Directory Structure

frontend/src/
  app/
    App.tsx
    routes.tsx
    providers.tsx
    theme.ts

  components/
    ui/
      Button.tsx
      GlassPanel.tsx
      Badge.tsx
      Modal.tsx
      Tooltip.tsx
      CommandPalette.tsx
      Progress.tsx
      Input.tsx
      Toggle.tsx
    intelligence/
      CaseDNA.tsx
      ReasoningMap.tsx
      PrecedentCard.tsx
      ContradictionRadar.tsx
      LegalGraph.tsx
      EvidenceCard.tsx
    document/
      DocumentViewer.tsx
      PageNavigator.tsx
      Highlight.tsx
      DocumentInsights.tsx
    research/
      ResearchWorkspace.tsx
      ResearchTree.tsx
      ResearchCopilot.tsx
      SearchBar.tsx
    layout/
      AppShell.tsx
      Sidebar.tsx
      Topbar.tsx
      WorkspaceHeader.tsx

  features/
    landing/
      HeroSection.tsx
      CaseUniverse.tsx
      ChaosToClaritySection.tsx
      ProductWalkthrough.tsx
    auth/
      AuthScreen.tsx
    dashboard/
      IntelligenceCockpit.tsx
    cases/
      CaseExplorer.tsx
      CaseDNAView.tsx
    research/
      PrecedentFinder.tsx
      ResearchCopilotPanel.tsx
      ComparisonWorkspace.tsx
    document/
      DocumentReader.tsx
    graph/
      KnowledgeGraph.tsx
    insights/
      ContradictionRadarView.tsx

  lib/
    api.ts
    query.ts
    utils.ts
    formatters.ts

  stores/
    app-store.ts
    research-store.ts
    case-store.ts
    ui-store.ts

  hooks/
    useCommandPalette.ts
    useDocumentNavigation.ts
    useCaseSelection.ts
    useSearchIntelligence.ts

  styles/
    tokens.css
    theme.css
    animations.css
    globals.css

## State Ownership

- App-level state: active workspace, theme, global navigation
- Research state: case collection, selected precedent, saved evidence
- Document state: current page, highlights, markers, AI sources
- Graph state: filters, selection, expansions, node relationships

## Component Relationships

- AppShell provides layout shell and theme
- IntelligenceCockpit composes search, active research, and evidence cards
- DocumentReader composes viewer, page navigator, and AI insight panel
- PrecedentFinder composes search engine, ranked results, and comparison details
- LegalGraph drives visualization and node selection toolkit

## Component Guidelines

- Use semantic naming and domain-driven contracts
- Keep UI primitive components theme-aware
- Prefer composition over large monolithic screens
- Build with React + TypeScript from the start
