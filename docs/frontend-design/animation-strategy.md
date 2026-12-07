# Animation Strategy

## Motion Philosophy

Animation should support clarity, confidence, and research flow. It should not distract from the legal work. Every transition should help the user understand relationships, states, or movement between information layers.

## Core Motion Behaviors

- Soft fade and slide on route changes
- Subtle node pulsing in case intelligence visuals
- Highlight transitions for evidence and citations
- Smooth zoom and depth transitions for graph interactions
- Controlled expand/collapse for legal issue panels
- Gentle shimmer and loading sequences for intelligence generation

## Timing

- Enter: 180ms to 260ms
- Hover: 120ms to 180ms
- Expand: 220ms to 320ms
- Graph motion: 400ms to 700ms
- Document highlight: 220ms to 380ms

## Easing

Use a restrained, premium easing curve such as cubic-bezier(0.2, 0.8, 0.2, 1). Avoid overly elastic motion.

## Motion Priorities

1. Research flow and navigation
2. Highlighting evidence and citations
3. Case and graph relationships
4. Loading and data transitions
5. Decorative motion last

## Reduced Motion

Provide a reduced-motion mode by checking the user's preference and lowering animation intensity or disabling non-essential transitions.

## Examples

- Case intelligence universe: slow drift, low amplitude
- Case DNA nodes: subtle emphasis on hover and focus
- Document page selection: highlight with a clear but soft pulse
- Precedent ranking: bar fill and order change with smooth animation
- Reasoning map: path emphasis with small glow on selection

## Constraints

- Never let motion block usability
- Avoid chaotic motion or high-energy loops
- Keep nodes and panels readable during movement
- Prefer clarity over spectacle
