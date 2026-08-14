# Synthetica · Multi-Agent Research Engine Design System (DESIGN.md)

> Extracted and compiled from Stitch Project **Multi-Agent Research Engine** (Project ID: `7872783986687302678`).

---

## 1. Brand & Aesthetic Identity

The design system is engineered for an elite AI research environment where clarity, focus, and technical precision are paramount. The visual language is **Modern Minimalist with a Technical Edge**, balancing machine-learning cold efficiency with a human-centric interface.

- **Theme**: Deep Research Dark Mode
- **Mood**: High-focus, intellectual rigor, sleek scientific tooling
- **Elevation Layers**:
  - `Level 0 (Base Background)`: `#051424` (Deep Obsidian Midnight)
  - `Level 1 (Containers / Low)`: `#0d1c2d`
  - `Level 2 (Active Panels / Cards)`: `#122131` with `1px` border of `#273647` / `#464554`
  - `Level 3 (High Panels / Focus)`: `#1c2b3c` / `#2c3a4c`
  - `Level 4 (Modals / Popovers)`: `#273647` with ambient indigo-tinted shadow (`rgba(99, 102, 241, 0.15)`)

---

## 2. Color Palette & Tokens

### Primary & Accent Colors
| Token Name | Hex Code | Purpose |
|---|---|---|
| `background` / `surface` | `#051424` | Foundation canvas |
| `surface-container-lowest` | `#010f1f` | Inset panels, code containers |
| `surface-container-low` | `#0d1c2d` | Sidebar background, secondary stage |
| `surface-container` | `#122131` | Main message cards, workflow node cards |
| `surface-container-high` | `#1c2b3c` | Hovered containers, badges |
| `surface-container-highest` | `#273647` | Active navigation tabs, borders |
| `surface-bright` | `#2c3a4c` | Highlighted surfaces, focused inputs |
| `primary` | `#c0c1ff` | Electric Indigo / periwinkle primary brand |
| `primary-container` | `#8083ff` | Vibrant action highlights, progress gradients |
| `on-primary` | `#1000a9` | High-contrast text on primary buttons |
| `secondary` | `#5de6ff` | Electric Soft Cyan (thinking states, active radar, links) |
| `secondary-container` | `#00cbe6` | Accent tags, data visualization |
| `tertiary` | `#bec6e0` | Muted steel/slate (secondary icons, metadata) |
| `on-surface` | `#d4e4fa` | High-legibility primary text |
| `on-surface-variant` | `#c7c4d7` | Muted descriptions, secondary labels |
| `outline` / `outline-variant` | `#908fa0` / `#464554` | Thin component borders |
| `error` | `#ffb4ab` | Error states, halt generation indicator |
| `success` | `#34d399` / `#10b981` | Completed agent checks, verified citations |

---

## 3. Typography Hierarchy

| Style Token | Font Family | Size | Weight | Line Height | Letter Spacing |
|---|---|---|---|---|---|
| `headline-lg` | `Inter`, sans-serif | 32px | 600 | 1.2 | -0.02em |
| `headline-md` | `Inter`, sans-serif | 20px | 500 | 1.4 | -0.01em |
| `body-lg` | `Inter`, sans-serif | 16px | 400 | 1.6 | normal |
| `body-sm` | `Inter`, sans-serif | 14px | 400 | 1.5 | normal |
| `label-caps` | `Inter`, sans-serif | 12px | 600 | 1.0 | +0.05em (UPPERCASE) |
| `code` | `JetBrains Mono`, monospace | 13px | 400 | 1.6 | normal |

---

## 4. Spacing, Geometry & Iconography

- **Radius Scale**:
  - `rounded`: `4px` (`0.25rem`)
  - `rounded-lg`: `8px` (`0.5rem`)
  - `rounded-xl`: `12px` (`0.75rem`)
  - `rounded-2xl`: `16px` (`1.0rem`)
  - `rounded-full`: `9999px`
- **Icon System**: Google Material Symbols Outlined (`science`, `history`, `settings`, `folder`, `memory`, `article`, `menu_book`, `edit_document`, `fact_check`, `tune`, `ios_share`, etc.)

---

## 5. Screen Architectures

### Screen 1: Research Chat (`87df98d2dcb94eb680de54c2e4b847fc`)
- **Left Navigation**: Synthetica brand, navigation links (Research, History, Settings), API Diagnostics, Engine Model configuration.
- **Center Stage**:
  - Top header with active research subject and live status badge.
  - User query speech bubble (`bg-primary text-on-primary rounded-2xl rounded-tr-none`).
  - System progress divider with pulsing memory icon.
  - Deep synthesized research response card with structured markdown, typography, and inline citation widgets.
  - Interactive bottom input bar with Send button, file attachment, and quick configuration pills.
- **Right Stage (Multi-Agent Workflow Panel)**:
  - 🌐 **01 · Search Agent**: Source count, domain chips (`arXiv.org`, `Nature Phys.`, `IEEE`), per-step timer.
  - ⚡ **02 · Reader Agent**: Active pulsing indicator, deep content extract preview, per-step timer.
  - 🖋️ **03 · Writer Chain**: Mini gradient progress bar, draft status, per-step timer.
  - ⚖️ **04 · Critic Chain**: Factual integrity status, score badge, per-step timer.

### Screen 2: Research History (`aa141e0cf1374869a2b3096e4b46c802`)
- **Timeline Canvas**: Vertical luminous timeline with pulsing nodes (`Today 14:32`, `Yesterday 09:15`, etc.).
- **Session Cards**: Query title, status chip (`Completed`, `Archived`, `Terminated`), involved agent badges (`Data Architect`, `Visual Engine`, `Scholar Agent`), exact execution latency (`4.2s`, `12.8s`), and one-click reload button.
