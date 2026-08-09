# Brand & Design Guidelines — Sticky Tasks

A short, reusable reference so any agent or contributor building this (or
future widgets in the same family) stays visually consistent instead of
improvising per-component.

## Name & tagline
- **Project name:** Sticky Tasks
- **Tagline:** A tiny sticky note that lives on your desktop.
- Use "Sticky Tasks" consistently in the README title, window title bar,
  tray tooltip, and release names — not "Task Widget," "TodoApp," etc.

## Voice
- Minimal, friendly, a little playful — never corporate or jargon-y.
- Short sentences. No exclamation-mark-heavy marketing tone.
- Placeholder/empty-state copy should sound human: "Add a task…" not
  "Enter task description here."

## Color tokens
Define these once (e.g. as constants at the top of the stylesheet file) and
reference them everywhere — never hardcode a hex value inline in a widget.

Palette matches VS Code's "Dark Modern" theme.

| Token | Hex | Use |
|---|---|---|
| `bg` | `#1e1e1e` | window/card background |
| `surface` | `#2a2d2e` | input fields, hover states |
| `border` | `#3c3c3c` | input borders, dividers |
| `accent` | `#0078d4` | primary buttons, focus states, checkbox tick |
| `accent-hover` | `#026ec1` | accent hover state |
| `text-primary` | `#cccccc` | body text, titles |
| `text-muted` | `#9d9d9d` | completed tasks, secondary labels |
| `danger` | `#f14c4c` | delete/close hover state |

Keep contrast between `text-primary` and `bg` high enough to stay readable
(this pairing already passes WCAG AA for normal text).

**Checkboxes don't fill solid on completion.** The box stays outlined
(`border`, or `accent` when checked/hovered); completing a task draws an
`accent`-colored tick inside it instead of filling the box with a color.
This matches how VS Code's own checkboxes read, and keeps "done" legible
without introducing a semantic color the rest of the UI doesn't use.

## Typography
- **Font family:** system default — Segoe UI on Windows.
- **Scale:**
  - Title / window label: 13px, semi-bold (600)
  - Body text (tasks): 13px, regular
  - Muted/secondary text: 12–13px, regular
- Don't introduce a second font family. Weight and color do the work of
  hierarchy, not font-switching.

## Spacing & shape
- **Spacing scale:** 4 / 8 / 12 / 16px. Pick from this scale for margins,
  padding, and gaps — don't use arbitrary values like 5px or 11px.
- **Corner radius:** 10–14px on cards, inputs, and buttons. Keep it
  consistent across all rounded elements in one view.
- **Shadow:** one soft drop shadow on the outer card only (blur ~30px,
  low-opacity black, slight downward offset). Don't stack shadows on
  inner elements too.

## Iconography
- The tray/app icon is generated in code, not a static asset, so it must
  stay simple enough to draw with basic shapes: a rounded square in `bg`
  with a single glyph or letterform in `accent`.
- If a custom `.ico` is added later, keep the same rounded-square silhouette
  and the same two-color palette (`bg` + `accent`) so it still matches the
  in-app UI.

## Motion (if/when animation is added)
- Keep any transitions short (150–200ms) and simple (fade or slight scale).
- No bouncy/elastic easing — it should feel calm, not playful-to-the-point
  of distracting, given this sits on the desktop all day.

## Applying this to new components
Before adding a new UI element, check it against this doc:
1. Does its color come from the token table above?
2. Does its spacing/radius come from the defined scale?
3. Does its copy match the voice guidelines?

If any answer is no, that's a signal to either adjust the component or
extend this doc deliberately — not to drift silently.

