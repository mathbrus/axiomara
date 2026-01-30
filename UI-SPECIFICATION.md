# UI Specification

Specification of UI improvements for the application under `/ui`.

---

## 1. CLI-like overall theme (Mistral-inspired, not too dark)

**Goal:** Shift the overall feel of the app to be more **CLI-like** (terminal-inspired, minimal, developer-friendly), with a **Mistral-inspired** aesthetic—but **not too dark**: the app should feel crisp and readable, not heavy or purely dark-mode.

**Reference:** Mistral's vibe is minimalist, terminal-first, with dark tones, clear typography, and optional warm/beige or subtle accent colors. Here we take that direction while keeping the UI **lighter than a full dark theme** (e.g. balanced contrast, lighter main content area, or soft charcoal instead of pure black).

**High-level proposed directions (to be detailed later):**

- **Color strategy**
  - Move away from generic gray/white toward a **CLI-inspired palette**: e.g. dark sidebar (charcoal / soft black) vs. a **lighter content area** (off-white, light gray, or very light warm tone) so the app doesn't feel "all dark."
  - Use **muted accents** where needed (e.g. borders, focus states, links)—aligned with Mistral's restrained use of color rather than bright UI chrome.
  - Ensure **sufficient contrast** for accessibility and readability in both sidebar and content.

- **Typography**
  - Prefer **clear, readable** fonts for body and headings; consider **monospace** (or monospace accents) for data, code snippets, IDs, and terminal-like elements to reinforce the CLI feel.
  - Keep hierarchy simple and consistent with a minimal, "document-like" or "terminal output" feel.

- **Components and chrome**
  - **Panels, cards, tables:** subtle borders or light background separation (e.g. terminal "frame" feel) rather than heavy shadows or rounded blobs.
  - **Buttons and controls:** flat or lightly outlined, minimal decoration; focus on clarity and action.
  - **Sidebar:** align its colors and typography with the new theme.

- **Layout and density**
  - Slightly **tighter, more structured** layout where it helps (e.g. lists, tables) without cramming—reminiscent of terminal density and alignment.
  - Consistent spacing and alignment; avoid "floating" or overly padded blocks.

- **Icons and imagery**
  - Use colorless, outline icons; ensure any new imagery (e.g. empty states, illustrations) stays monochrome or low-color and consistent with the CLI style.

**Out of scope for this high-level spec:** Exact hex values, font names, component-by-component specs, or dark/light mode behavior—to be detailed in a later pass.

**Result:** The app feels more CLI-like and Mistral-inspired: minimal, clear, terminal-friendly, with a balanced palette that stays readable and "not too dark."

---

*Further UI improvement items can be added below.*
