# Requirements Document

## Introduction

The Premium Cursor-Following Interaction System adds a layered set of GPU-friendly, accessible micro-interaction effects to the AI Placement OS frontend (Next.js 16 / React 19 / Framer Motion 12 / Tailwind CSS 4). The feature introduces a global ambient cursor glow, per-card spotlight gradients, subtle 3D card tilt, magnetic button behaviour, a lightweight cursor trail, enhanced CSS hover states, and a cursor-aware border highlight — all without modifying the backend, authentication layer, or existing glassmorphism colour palette. Every effect must degrade gracefully on touch devices and under `prefers-reduced-motion: reduce`.

No new npm packages are required; the implementation uses the already-installed Framer Motion 12 library together with CSS custom properties and `requestAnimationFrame`.

## Glossary

- **CursorEffects**: A React client component (`components/common/CursorEffects.tsx`) that renders the global cursor glow and cursor trail overlays. Mounted once in `app/layout.tsx`.
- **TiltCard**: A React client component (`components/common/TiltCard.tsx`) that wraps any card element and applies a subtle 3D perspective tilt driven by Framer Motion `MotionValues`.
- **MagneticButton**: A React client component (`components/common/MagneticButton.tsx`) that wraps a button or interactive element and applies a spring-based magnetic pull toward the cursor.
- **useCursorPosition**: A shared React hook (`hooks/useCursorPosition.ts`) that tracks the global mouse position using `requestAnimationFrame` without triggering React re-renders on every frame.
- **CSS Custom Properties**: CSS variables (`--mouse-x`, `--mouse-y`, `--cursor-x`, `--cursor-y`) written directly to DOM elements via `element.style.setProperty()` on the main thread, bypassing React's render cycle.
- **Lerp**: Linear interpolation — `current + (target − current) × factor` — used to smoothly lag the glow behind the actual cursor position.
- **MotionValue**: A Framer Motion primitive that stores a value and triggers CSS updates without React re-renders.
- **Reduced-Motion Mode**: The operating-system preference exposed as `prefers-reduced-motion: reduce` and via Framer Motion's `useReducedMotion()` hook.
- **Touch Device**: Any device where `@media (hover: hover) and (pointer: fine)` is false, i.e. primary input is a finger or stylus.
- **Glass Card**: Any element bearing the `.glass-card` CSS class from `app/globals.css`.
- **Problem Card**: Any element bearing the `.problem-card` CSS class (coding problem list items).
- **Gradient Button**: Any element bearing the `.gradient-button` or `.solve-btn` CSS class.
- **Stat Card**: Dashboard metric/readiness cards rendered inside `app/dashboard/page.tsx`.
- **Resume Card**: Upload and result section cards inside `app/resume/page.tsx`.
- **Mentor Card**: Chat suggestion chips rendered by `components/mentor/SuggestionCard.tsx`.
- **Primary CTA**: The "Analyze Resume", "Run", "AI Review", and "Solve" buttons that carry the `gradient-button` or `solve-btn` class.

---

## Requirements

### Requirement 1: Global Cursor Ambient Glow

**User Story:** As a user browsing the application, I want to see a subtle radial glow that follows my cursor across the entire viewport, so that the UI feels premium and alive without being distracting.

#### Acceptance Criteria

1. THE CursorEffects component SHALL render a single full-viewport overlay `<div>` with `pointer-events: none` and a z-index below all application content.
2. WHEN the user moves the mouse, THE CursorEffects component SHALL update the glow position using `requestAnimationFrame` and CSS custom properties, not React `setState`.
3. THE CursorEffects component SHALL apply linear interpolation (lerp factor ≤ 0.12) so the glow lags slightly behind the actual cursor.
4. THE glow SHALL use a `radial-gradient` with indigo/violet tones (centred around `#6366f1` / `#a855f7`) and a maximum opacity of 0.15.
5. THE glow SHALL have a diameter of approximately 600 px.
6. WHILE running on a touch device (where `@media (hover: hover) and (pointer: fine)` does not match), THE CursorEffects component SHALL render nothing.
7. IF `prefers-reduced-motion: reduce` is active, THEN THE CursorEffects component SHALL render nothing.
8. THE CursorEffects component SHALL be mounted exactly once inside the `<body>` element in `app/layout.tsx`.

---

### Requirement 2: Per-Card Cursor Spotlight

**User Story:** As a user hovering over cards, I want to see a subtle spotlight gradient centred on my cursor position within the card, so that the glassmorphism surfaces feel interactive and responsive.

#### Acceptance Criteria

1. WHEN the user moves the mouse over a card, THE Card SHALL update the CSS custom properties `--mouse-x` and `--mouse-y` to reflect the cursor position relative to the card's own bounding box, using a DOM `mousemove` event handler without React `setState`.
2. THE spotlight SHALL be implemented as a CSS `radial-gradient` referencing `--mouse-x` and `--mouse-y`, applied as a `::before` pseudo-element or `background` overlay on the card.
3. THE spotlight gradient SHALL use indigo/violet tones at opacity ≤ 0.12 so it does not obscure card content.
4. THE spotlight effect SHALL be applied to: dashboard stat cards, coding problem cards, resume upload and result cards, and mentor suggestion chips.
5. WHILE running on a touch device, THE spotlight SHALL NOT be rendered.
6. IF `prefers-reduced-motion: reduce` is active, THEN THE spotlight MAY remain visible but SHALL NOT animate position transitions.

---

### Requirement 3: Card 3D Tilt Effect

**User Story:** As a user hovering over interactive cards, I want to see a subtle 3D tilt that follows my cursor within the card, so that the interface has a premium, physical quality.

#### Acceptance Criteria

1. THE TiltCard component SHALL accept `children`, an optional `className`, and an optional `disabled` prop.
2. WHEN the user moves the mouse within a TiltCard, THE TiltCard SHALL apply `rotateX` and `rotateY` Framer Motion transforms, each clamped to a maximum absolute value of 2 degrees.
3. WHEN the user's cursor leaves a TiltCard, THE TiltCard SHALL return to `rotateX: 0, rotateY: 0` using Framer Motion spring physics (stiffness ≥ 300, damping ≥ 25).
4. THE TiltCard SHALL use Framer Motion `MotionValues` and `useTransform` so tilt updates do not trigger React re-renders.
5. THE TiltCard SHALL be applied to: dashboard stat cards, coding problem cards, resume section cards, and AI Mentor suggestion cards.
6. IF `prefers-reduced-motion: reduce` is active OR the `disabled` prop is `true`, THEN THE TiltCard SHALL render its children with no tilt transform applied.
7. WHILE running on a touch device, THE TiltCard SHALL render its children with no tilt transform applied.

---

### Requirement 4: Magnetic Button Effect

**User Story:** As a user hovering near a primary call-to-action button, I want the button to subtly attract toward my cursor, so that the interaction feels playful and premium.

#### Acceptance Criteria

1. THE MagneticButton component SHALL accept `children`, an optional `className`, `strength` (default 0.4), and an optional `disabled` prop.
2. WHEN the user hovers over a MagneticButton, THE MagneticButton SHALL translate itself toward the cursor by 3–5 px maximum (determined by `strength × offset`).
3. WHEN the user's cursor leaves a MagneticButton, THE MagneticButton SHALL return to its original position using Framer Motion spring physics (stiffness ≥ 400, damping ≥ 20).
4. WHERE an icon element is a direct child of MagneticButton, THE MagneticButton SHALL translate the icon an additional 1–2 px beyond the button's own movement.
5. THE MagneticButton SHALL use Framer Motion `MotionValues` so position updates do not trigger React re-renders.
6. THE MagneticButton SHALL be applied to: the "Run" button, "AI Review" button, "Solve" button, and "Analyze Resume" submit button.
7. IF `prefers-reduced-motion: reduce` is active OR the `disabled` prop is `true`, THEN THE MagneticButton SHALL render its children with no translation applied.
8. WHILE running on a touch device, THE MagneticButton SHALL render its children with no translation applied.

---

### Requirement 5: Cursor Trail

**User Story:** As a user moving the mouse across the page, I want to see an extremely subtle trail of fading dots behind the cursor, so that pointer movement is visually acknowledged without disrupting the experience.

#### Acceptance Criteria

1. THE CursorEffects component SHALL render 3–5 small circular trail dots as part of its overlay.
2. THE trail dots SHALL have `pointer-events: none` and SHALL NOT interfere with any click, hover, or focus events.
3. WHEN the user moves the mouse, THE trail dots SHALL follow the cursor with increasing positional lag from front to back, using `requestAnimationFrame`.
4. THE trail dots SHALL fade out with decreasing opacity (range: 0.35 → 0.05 from first to last dot) and decreasing diameter (range: 6 px → 2 px).
5. IF `prefers-reduced-motion: reduce` is active, THEN THE CursorEffects component SHALL NOT render trail dots.
6. WHILE running on a touch device, THE CursorEffects component SHALL NOT render trail dots.
7. THE trail implementation SHALL NOT use `setTimeout` for each frame; it SHALL use a single `requestAnimationFrame` loop shared with the ambient glow update.

---

### Requirement 6: Enhanced CSS Hover States

**User Story:** As a user, I want glass cards and buttons to have richer hover feedback than at present, so that the interface feels more responsive without any JavaScript.

#### Acceptance Criteria

1. THE `.glass-card:hover` rule in `app/globals.css` SHALL add a soft indigo box-shadow glow (`0 0 0 1px rgba(99,102,241,0.25), 0 0 24px rgba(99,102,241,0.10)`) in addition to the existing border-colour change.
2. THE `.gradient-button:hover` rule SHALL include `transform: scale(1.02)` and a brighter box-shadow (`0 0 24px rgba(99,102,241,0.50)`).
3. THE `.gradient-button:active` rule SHALL include `transform: scale(0.97)`.
4. THE `.solve-btn:hover` rule SHALL include a brighter box-shadow (`0 0 20px rgba(99,102,241,0.45)`) without duplicating the existing `transform: scale(1.03)`.
5. WHERE `prefers-reduced-motion: reduce` is active, THE `app/globals.css` reduced-motion block SHALL suppress `transform` changes on `.gradient-button`, `.glass-card`, and `.solve-btn`.
6. THE existing `.problem-card:hover`, `.solve-btn:hover`, `.editor-focused-glow`, and `.badge-*:hover` rules SHALL be preserved unchanged.

---

### Requirement 7: Cursor-Aware Border Highlight

**User Story:** As a user hovering close to the edge of a premium card, I want the card border nearest my cursor to glow brighter, so that premium cards have a distinctive interactive quality.

#### Acceptance Criteria

1. THE cursor-aware border effect SHALL be implemented using CSS `conic-gradient` (or an equivalent CSS-only technique) referencing `--mouse-x` and `--mouse-y` set by the spotlight handler from Requirement 2.
2. THE border highlight SHALL be extremely subtle — border opacity SHALL NOT exceed 0.5 on the lit side and SHALL fade to near-transparent on the opposite side.
3. THE cursor-aware border SHALL be applied to the same card set as the spotlight (Requirement 2.4): dashboard stat cards, coding problem cards, resume cards, and mentor suggestion chips.
4. IF `prefers-reduced-motion: reduce` is active, THEN THE border highlight SHALL remain static (no animated gradient transition).
5. WHILE running on a touch device, THE cursor-aware border SHALL NOT be rendered.

---

### Requirement 8: Performance Constraints

**User Story:** As a user, I want all cursor interaction effects to be smooth and non-blocking, so that scrolling, clicking, and typing are never impeded.

#### Acceptance Criteria

1. THE System SHALL NOT call React `setState` inside any `mousemove` or `pointermove` event handler used for position tracking.
2. THE System SHALL update cursor positions exclusively via CSS custom properties (`element.style.setProperty`) or Framer Motion `MotionValue.set()`.
3. THE System SHALL batch all per-frame updates (glow + trail + spotlight) into a single `requestAnimationFrame` callback.
4. THE TiltCard and MagneticButton components SHALL use Framer Motion `MotionValues` and `useTransform` for all positional animation, ensuring transforms run on the compositor thread.
5. THE System SHALL NOT introduce layout shifts (CLS > 0) during normal cursor movement.
6. THE CursorEffects overlay SHALL use `will-change: transform` on the glow element to hint GPU compositing.
7. THE System SHALL clean up all `requestAnimationFrame` handles and event listeners in component unmount (`useEffect` cleanup functions).

---

### Requirement 9: Mobile and Touch Device Handling

**User Story:** As a user on a touch device, I want the cursor effects to be completely absent, so that the page is not cluttered with invisible or broken mouse-only UI artefacts.

#### Acceptance Criteria

1. THE CursorEffects component SHALL gate all rendering and event-listener registration behind a runtime check for `window.matchMedia('(hover: hover) and (pointer: fine)').matches`.
2. THE TiltCard component SHALL gate tilt transform application behind the same media query check.
3. THE MagneticButton component SHALL gate magnetic translation behind the same media query check.
4. THE CSS spotlight and cursor-aware border rules SHALL be scoped inside a `@media (hover: hover) and (pointer: fine)` block in `app/globals.css`.
5. IF the media query check is false at mount time, THEN the respective components SHALL render their children unmodified with no additional DOM nodes.

---

### Requirement 10: Accessibility — Reduced Motion

**User Story:** As a user who has enabled "reduce motion" in their OS settings, I want all animated cursor effects to be entirely disabled, so that the application does not trigger discomfort or distraction.

#### Acceptance Criteria

1. THE CursorEffects component SHALL use `useReducedMotion()` from Framer Motion and SHALL render nothing (return `null`) when reduced motion is active.
2. THE TiltCard component SHALL use `useReducedMotion()` and SHALL apply no tilt transform when reduced motion is active, rendering children with no additional wrapper styles.
3. THE MagneticButton component SHALL use `useReducedMotion()` and SHALL apply no translation when reduced motion is active.
4. THE `app/globals.css` `@media (prefers-reduced-motion: reduce)` block SHALL include rules that suppress `transform` on `.gradient-button`, `.glass-card`, and `.solve-btn` in addition to all currently suppressed selectors.
5. IF reduced motion is active, THEN THE application SHALL retain all existing non-motion styles (colour, opacity, border, background) unaffected.
