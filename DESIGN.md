---
name: Sistema de Reserva de Laboratorios URP
description: Institutional blue-and-slate dashboard system for reserving URP laboratory hours — hairline-separated surfaces, system type, tinted status, availability rendered as pills.
colors:
  primary: "#1e3a8a"
  primary-light: "#3b82f6"
  primary-hover: "#1d4ed8"
  action-blue: "#2563eb"
  accent-sky: "#38bdf8"
  bg-main: "#f8fafc"
  surface: "#ffffff"
  surface-sunken: "#f1f5f9"
  border: "#e2e8f0"
  text-main: "#0f172a"
  text-muted: "#64748b"
  text-faint: "#94a3b8"
  slate-deep: "#1e293b"
  danger: "#ef4444"
  success: "#10b981"
  warning: "#f59e0b"
typography:
  display:
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'
    fontSize: "26px"
    fontWeight: 700
    lineHeight: "normal"
  stat:
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'
    fontSize: "28px"
    fontWeight: 700
    lineHeight: "normal"
  title:
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'
    fontSize: "18px"
    fontWeight: 700
    lineHeight: "normal"
  body:
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'
    fontSize: "14px"
    fontWeight: 400
    lineHeight: "normal"
  label:
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'
    fontSize: "13px"
    fontWeight: 600
    lineHeight: "normal"
  caption:
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'
    fontSize: "12px"
    fontWeight: 600
    lineHeight: "normal"
rounded:
  control: "6px"
  callout: "8px"
  radius: "10px"
  bubble: "12px"
  overlay: "14px"
  slot: "20px"
  pill: "9999px"
  circle: "50%"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "32px"
  xxl: "40px"
components:
  button-primary:
    backgroundColor: "{colors.primary-light}"
    textColor: "#ffffff"
    rounded: "{rounded.control}"
    padding: "10px 18px"
    typography: "{typography.body}"
  button-primary-hover:
    backgroundColor: "{colors.primary-hover}"
  button-danger:
    backgroundColor: "{colors.danger}"
    textColor: "#ffffff"
    rounded: "{rounded.control}"
    padding: "10px 18px"
    typography: "{typography.body}"
  button-outline:
    backgroundColor: "transparent"
    textColor: "{colors.text-main}"
    rounded: "{rounded.control}"
    padding: "10px 18px"
    typography: "{typography.body}"
  input:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text-main}"
    rounded: "{rounded.control}"
    padding: "10px 14px"
    typography: "{typography.body}"
    width: "100%"
  nav-item:
    textColor: "{colors.text-faint}"
    rounded: "{rounded.radius}"
    padding: "12px 14px"
    typography: "{typography.body}"
  nav-item-active:
    backgroundColor: "{colors.slate-deep}"
    textColor: "{colors.accent-sky}"
  card:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.radius}"
    padding: "24px"
  badge-success:
    backgroundColor: "#dcfce7"
    textColor: "#15803d"
    rounded: "{rounded.pill}"
    padding: "4px 10px"
    typography: "{typography.caption}"
  badge-warning:
    backgroundColor: "#fef3c7"
    textColor: "#b45309"
    rounded: "{rounded.pill}"
    padding: "4px 10px"
    typography: "{typography.caption}"
  badge-danger:
    backgroundColor: "#fee2e2"
    textColor: "#b91c1c"
    rounded: "{rounded.pill}"
    padding: "4px 10px"
    typography: "{typography.caption}"
  badge-info:
    backgroundColor: "#e0f2fe"
    textColor: "#0369a1"
    rounded: "{rounded.pill}"
    padding: "4px 10px"
    typography: "{typography.caption}"
  slot-pill:
    backgroundColor: "#f0fdf4"
    textColor: "#166534"
    rounded: "{rounded.slot}"
    padding: "8px 16px"
    typography: "{typography.label}"
  bubble-user:
    backgroundColor: "{colors.action-blue}"
    textColor: "#ffffff"
    rounded: "{rounded.bubble}"
    padding: "10px 14px"
  bubble-assistant:
    backgroundColor: "{colors.surface-sunken}"
    textColor: "{colors.slate-deep}"
    rounded: "{rounded.bubble}"
    padding: "10px 14px"
  callout-success:
    backgroundColor: "#f0fdf4"
    textColor: "#166534"
    rounded: "{rounded.callout}"
    padding: "16px"
  callout-danger:
    backgroundColor: "#fef2f2"
    textColor: "#991b1b"
    rounded: "{rounded.callout}"
    padding: "16px"
---

# Design System: Sistema de Reserva de Laboratorios URP

## Overview

**Creative North Star: "The Blue Hour Timetable"**

Every screen reads as an operational timetable rather than a brochure: crisp white surfaces laid on a cool near-white canvas (`#f8fafc`), held apart by 1px hairlines (`#e2e8f0`), with the blue family carrying every interaction and the slate family articulating every word. The personality is precise, institutional, and quietly modern — the register of an engineering dean's office that adopted rigorous digital product standards, avoiding the superficial distractions of consumer apps. The entire interface exists to make the *free hour* instantly discoverable, bookable, and verifiable in under a minute.

Density is deliberate and information-first. Metric cards, laboratory inventories, live availability blocks, and audit records pack into structured columns without ornamental filler or decorative illustrations. The voice stays in formal, student-facing Spanish in the incumbent university register ("Disponibilidad y Creación de Reservas", "Mis Reservas / Cancelación"). Spatial depth is flat by design: planar surfaces separate through tone and 1px borders, reserving elevation strictly for elements that float above the layout — the conversational AI assistant and its trigger launcher.

**Confirmed Visual Anti-References:**
- No custom webfonts or external CDN font imports.
- No second accent hue (no purple, yellow, or teal accents outside semantic status).
- No resting drop-shadows on cards, tables, or structural containers.
- No gradients beyond the two established signatures (sidebar URP logo tile and the floating chat button).
- No modal overlays, popups, or multi-step booking wizards when an inline autofill workflow serves the student faster.

**Key Characteristics:**
- **Single Blue Spectrum:** Cohesive institutional blue ramp (Working Blue `#3b82f6` for actions, Pressed Blue `#1d4ed8` on hover) with Signal Sky (`#38bdf8`) strictly reserved for active states.
- **Slate Neutral Scale:** From cool Lab Canvas (`#f8fafc`) to deep slate ink (`#0f172a`), mirroring university print precision.
- **System Typography:** Clean platform font stack where hierarchy is communicated via font size (12 to 28px), weight (400, 600, 700), and slate contrast.
- **Hairline Construction:** Flat, 1px structural borders replace drop-shadows as the universal container separator.
- **Tinted Status Language:** Low-contrast pastel backgrounds paired with dark family ink for operational state, avoiding alarming raw colors.
- **Hour Slot Signature:** Fully rounded pale-green pills (`#f0fdf4` / `#166534`) that invite single-click form autofill.

## Colors

The palette is a cool institutional blue-and-slate: one blue family for interaction, a sky accent for live state, three semantic hues, and an eight-value slate neutral scale from canvas to deep.

### Primary
- **Deep Institutional Navy** (#1e3a8a): the declared brand anchor in `:root`, held as the dark end of the blue family. Reserved for brand surfaces and deep university headers.
- **Working Blue** (#3b82f6): the working action color — every primary button fill and input focus ring. The commit color for student bookings.
- **Pressed Blue** (#1d4ed8): the hover state of Working Blue, and the dark stop of the chat button's gradient.
- **Signal Blue** (#2563eb): the mid-tone used inside the two gradients the product owns (sidebar logo tile, chat button) and as the user's conversational chat bubble.

### Secondary
- **Signal Sky** (#38bdf8): the active accent. Marks live context: the selected sidebar nav item, the end stop of the logo gradient, and the AI sparkle in the chat header. Never used as a large background fill.

### Tertiary
- **Danger Red** (#ef4444): destructive actions (cancellation of active reservations) and validation error text.
- **Success Emerald** (#10b981): declared brand success hue; in UI states, rendered through tinted pairings (see Components).
- **Warning Amber** (#f59e0b): consultation-only laboratory badges and operational notices.

### Neutral
- **Lab Canvas** (#f8fafc): the page background behind every card, reused as the fill of inline regulation-result blocks.
- **Paper White** (#ffffff): cards, form fields, table surfaces, and the chat window background.
- **Sunken Slate** (#f1f5f9): the assistant's chat bubble, outline button hover fill, and table row separator hairlines.
- **Hairline** (#e2e8f0): the structural 1px border under cards, inputs, buttons, and table rules.
- **Ink** (#0f172a): primary body copy, headings, and the sidebar background slab.
- **Slate Muted** (#64748b): secondary copy, card labels, table headers, and agent thinking indicators.
- **Slate Faint** (#94a3b8): idle navigation labels and empty-state placeholders.
- **Deep Slate** (#1e293b): sidebar active/hover backgrounds and assistant bubble text.

### Named Rules
**The Signal Sky Rule.** Signal Sky marks what is live or active and nothing else: the current nav item, the logo gradient end, the AI sparkle. It never fills a surface and never sets body copy.

**The Tinted Status Rule.** Status is never a raw hue on white. It is a tinted background with a dark ink of the same family; saturated hues appear only on destructive actions and inline errors.

## Typography

**Display Font:** `-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif`
**Body Font:** the same system stack — one unified family across all surfaces.
**Label/Mono Font:** none. Monospace is omitted to preserve institutional consistency.

**Character:** utilitarian, legible, and unpretentious. The platform default ensures zero font-load lag and maximum readability on laboratory computers. Hierarchy is conveyed through size, weight, and slate tonal variation.

### Hierarchy
- **Display** (700, 26px, normal): the `h1` page title opening each of the six navigation views. Exactly one per screen.
- **Stat** (700, 28px, normal): the quantitative metric numeral inside dashboard cards ("24", "3"), paired with a 13px muted label.
- **Title** (700, 18px, normal): card headers ("Accesos Rápidos", "Formulario de Reserva") and laboratory names.
- **Body** (400, 14px, normal): standard text, table cells, nav links, buttons, inputs. Looser line-height (1.45–1.5) for long RAG passages and chat bubbles.
- **Label** (600, 13px, normal): form input labels, table column headers, and hour slot pills.
- **Caption** (600, 12px, normal): badge text and small print; regular weight on sidebar subtitle.

### Named Rules
**The System-Face Rule.** No webfont is ever loaded — no `@font-face`, no font link in `index.html`. New screens get hierarchy from size, weight, and slate tone, never from a typeface change.

## Layout

The application utilizes a responsive two-pane layout: on desktop, a 260px dark sidebar that never scrolls and an independent `main-content` pane that scrolls vertically. The desktop app shell is pinned to `100vh` with overflow clipped at the root container.

Content is organized in full-width cards separated by 24px vertical gaps, split into 2-column or 3-column equal grids (20px gap) for metric counters, laboratory cards, and input rows. Padding in the main content pane is 32px top and 40px horizontally on desktop, scaling smoothly on intermediate and mobile viewports.

Spacing rhythm follows a practical, coarse scale: 8px between labels and controls, 16px between form groups, 24px internal card padding and stack spacing, 32px/40px desktop page gutters.

### Responsive Breakpoints
- **Desktop (≥ 1024px):** Fixed 260px sidebar, `32px 40px` main content gutters, 3-column metric cards, 2-column lab cards and input fields.
- **Tablet / Intermediate (≤ 900px):** Metric grid collapses to 2 columns (`repeat(2, 1fr)`), main content padding scales to `24px 28px`.
- **Mobile (≤ 768px):** The frame collapses into a single vertical scroll stream. The dark sidebar becomes a compact top header with horizontal destination chips; the main content expands edge-to-edge with `20px 16px` gutters. Grids collapse to a single readable column (`1fr`, 16px gap), tabular ledgers become horizontally scrollable via `.table-responsive`, and the floating AI chat window scales dynamically to `width: calc(100vw - 32px)`.

### Named Rules
**The Progressive Disclosure Rule.** Complex multi-stage actions (such as laboratory reservation) must be sequenced in numbered linear stages within a single card plane, rather than being fragmented across disconnected floating cards.

## Elevation & Depth

The system is flat by default, relying on tonal contrast and hairline borders rather than elevation ramps. Cards, tables, and form panels rest directly on the Lab Canvas (`#f8fafc`) separated by 1px Hairline borders (`#e2e8f0`). Shadows are reserved solely for elements that genuinely float in three-dimensional space above the page canvas — the AI assistant window and its launcher button — plus the interactive focus ring.

Depth is conveyed through tonal layering: `#f8fafc` canvas behind `#ffffff` paper cards, with `#f1f5f9` sunken fills for secondary states. There is no tonal elevation ladder and no backdrop blur scrim.

### Shadow Vocabulary
- **Resting card** (`box-shadow: 0 1px 3px rgba(0,0,0,0.05)`): every `.card` — a gentle 1px micro-lift keeping white paper distinct against the off-white canvas.
- **Floating overlay** (`box-shadow: 0 10px 30px rgba(0,0,0,0.18)`): applied exclusively to the open AI chat window.
- **Accent glow** (`box-shadow: 0 4px 15px rgba(37,99,235,0.4)`): the chat launcher FAB, tying the floating action to the primary brand hue.
- **Focus ring** (`box-shadow: 0 0 0 3px rgba(59,130,246,0.15)`): active focus indicator on form fields, paired with Working Blue border transition.

Hover interactions do not escalate drop-shadows; they use subtle geometric shifts (`translateY(-2px)` on slot pills, `scale(1.08)` on the chat FAB) and background color shifts.

### Named Rules
**The Flat-By-Default Rule.** Surfaces are flat at rest. Shadow appears only as a response to active focus state or genuine spatial elevation (floating chat assistant) — never on resting cards, panels, or the sidebar.

**The Hairline Separation Rule.** 1px `#e2e8f0` borders perform the structural containment and boundary definition that drop-shadows or skeuomorphic cards perform elsewhere.

## Shapes

Corners are gently rounded and role-coded:
- **Controls (buttons, inputs):** `6px` radius (`{rounded.control}`) for crisp, tactile interactive affordances.
- **Feedback Callouts & Logo:** `8px` radius (`{rounded.callout}`) for alert banners and the sidebar brand tile.
- **Containers (cards, nav items):** `10px` radius (`{rounded.radius}`) for primary content blocks.
- **Chat Bubbles:** `12px` radius (`{rounded.bubble}`) with an asymmetric `2px` tail corner pointing toward the speaker.
- **Floating Chrome (chat window):** `14px` radius (`{rounded.overlay}`) for the expanded assistant panel.
- **Hour Slots:** `20px` radius (`{rounded.slot}`) providing a friendly pill silhouette at `32px` total height.
- **Status Badges:** `9999px` (`{rounded.pill}`) for read-only status chips.
- **Chat Launcher:** `50%` (`{rounded.circle}`) for the 58px floating action circle.

Borders are strictly 1px Hairline (`#e2e8f0`), with data table headers utilizing a `2px solid #e2e8f0` dividing line.

### Named Rules
**The Pill Rule.** Fully rounded (pill) geometry is reserved for state indicators that users scan, not for primary commit actions: status badges and available-hour pills. Primary buttons and structural cards maintain clean 6px and 10px corners.

## Components

The system is focused and disciplined: three button variants, one input field style, one navigation link style, universal cards, four status badges, data tables, feedback callouts, and two signature components.

### Buttons
*Workhorse interactive triggers with restrained micro-feedback: immediate, clear commitments with no decorative flourishes.*
- **Shape:** gently rounded (`6px`), inline-flex, icon and label separated by an 8px gap.
- **Primary:** Working Blue (`#3b82f6`) fill with Paper White label at 14px/600, `10px 18px` padding, Lucide icon at 16–18px. Used for commit actions: Reservar, Buscar, Consultar, Confirmar.
- **Hover / Focus:** fills Pressed Blue (`#1d4ed8`) over 0.2s; keyboard focus draws a 2px Working Blue outline with 2px offset.
- **Danger:** Danger Red (`#ef4444`) fill, hover darkens to `#dc2626`; reserved for cancellation of student bookings.
- **Outline:** transparent with Hairline border (`#e2e8f0`) and Ink label; hover fills Sunken Slate (`#f1f5f9`). Used for secondary paths ("Consultar Reglamento").

### Chips / Badges
*Informational, read-only status tags: low-contrast pastel pills with high-contrast text to communicate operational state at a glance.*
- **Style:** fully rounded pill (`9999px`), `4px 10px`, 12px/600 caption typography — a tinted background with dark family ink.
- **State:** four pairs carry all status in the product:
  - *Success* (`#dcfce7` bg, `#15803d` text): Reservable, Operativo, Activa.
  - *Warning* (`#fef3c7` bg, `#b45309` text): Solo Consulta, Auditoría.
  - *Danger* (`#fee2e2` bg, `#b91c1c` text): Cancelada, Fuera de servicio.
  - *Info* (`#e0f2fe` bg, `#0369a1` text): Horas libres, Citas de artículos de reglamento.
- Badges are strictly read-only and carry no hover or click states.

### Cards / Containers
*Quiet structural planes: crisp white containment blocks that organize dense university data through hairline borders rather than heavy shadows.*
- **Corner Style:** gently curved (`10px`).
- **Background:** Paper White (`#ffffff`) on Lab Canvas (`#f8fafc`).
- **Shadow Strategy:** resting-card whisper (`0 1px 3px rgba(0,0,0,0.05)`).
- **Border:** 1px Hairline (`#e2e8f0`) on all four sides.
- **Internal Padding:** 24px, with 24px vertical separation between stacked cards.

### Inputs / Fields
*Clean, distraction-free data collection fields: sharp focus states with blue outline halos to guide student input securely.*
- **Style:** Paper White fill, 1px Hairline border (`#e2e8f0`), `6px` radius, `10px 14px` padding, 14px text.
- **Focus:** border switches to Working Blue (`#3b82f6`) with a 3px halo at 15% opacity (`rgba(59,130,246,0.15)`); `outline: none`.
- **Error / Disabled:** errors render as 13px Danger Red (`#ef4444`) text below the input. Disabled inputs (chat input during agent thinking) utilize native browser dimming.

### Navigation
*High-contrast anchor links in the dark slate sidebar: clear location hierarchy with sky-accent active indicators.*
- **Style:** fixed row in the dark sidebar — 14px/500, Slate Faint (`#94a3b8`) label, 18px Lucide icon, `12px 14px` padding, `10px` radius, 4px margin between rows.
- **States:** idle is Slate Faint on Ink; hover and active fill with Deep Slate (`#1e293b`) and transition text to Signal Sky (`#38bdf8`) over 0.2s.
- **Mobile treatment:** fixed sidebar remains 260px desktop anchor.

### Tables & Ledgers
*High-density tabular ledgers for audits, inventory, and reservations: strict horizontal rules with clear hierarchy.*
- **Style:** 100% width, collapsed borders, left-aligned typography.
- **Header:** `2px solid #e2e8f0` bottom rule, 13px/600 Slate Muted (`#64748b`) text, `10px` cell padding.
- **Rows:** `1px solid #f1f5f9` bottom hairline, 14px body text, `12px 10px` cell padding. Inline cancellation triggers use mini danger buttons (`6px 12px`, 12px font).

### Result Callouts & Banners
*Immediate post-submission feedback panels: full-width tinted callouts that confirm reservations or explain policy rejections.*
- **Success Banner:** `#f0fdf4` background, `1px solid #bbf7d0`, `#166534` text, `8px` radius, paired with `CheckCircle2` icon. Summarizes reservation ID, student name, lab, and email dispatch status.
- **Rejection Banner:** `#fef2f2` background, `1px solid #fecaca`, `#991b1b` text, `8px` radius, paired with `AlertCircle` icon. Displays the specific server validation refusal reason.

### Signature Components
- **Hour Slot Pill**
  *The availability engine made visible: interactive green badges that act as instant form-autofill triggers.*
  A pale-green container (`#f0fdf4`) with green border (`#bbf7d0`), dark forest green ink (`#166534`), and a `🟢` indicator. Fully rounded (`20px` radius), `8px 16px` padding, 13px/600 font. Hover lifts the pill 2px (`transform: translateY(-2px)`) and darkens the fill to `#dcfce7`. Clicking immediately populates `horaInicio` and `horaFin` into the reservation form without requiring manual typing.
- **Chat Widget (Floating Assistant)**
  *A persistent, floating companion: distinct rounded launcher that expands into an accessible, branded conversational panel.*
  A fixed 58px circular trigger (`50%` radius) with gradient fill (`#2563eb` to `#1d4ed8`) and blue accent glow (`0 4px 15px rgba(37,99,235,0.4)`), expanding into a 390×540px Paper White panel (`14px` radius, `0 10px 30px rgba(0,0,0,0.18)` shadow). The header features Ink background (`#0f172a`), Signal Sky (`#38bdf8`) sparkle icon, and conversation reset trigger. Message bubbles are capped at 82% width with asymmetric `2px` corners (Signal Blue for student; Sunken Slate `#f1f5f9` with Deep Slate `#1e293b` ink for assistant).

## Do's and Don'ts

### Do:
- **Do** compose screens from Paper White (`#ffffff`) cards on Lab Canvas (`#f8fafc`), separated by 1px Hairline borders (`#e2e8f0`) — borders first, shadows never.
- **Do** keep the blue family as the exclusive interactive colorway: Working Blue (`#3b82f6`) for actions, Pressed Blue (`#1d4ed8`) for hover, and Signal Sky (`#38bdf8`) for live/active signals.
- **Do** report every operational status through the four tinted badge pairs with dark family ink on pale pastel fills.
- **Do** render availability as interactive, fully rounded Hour Slot Pills (`#f0fdf4`, `20px` radius, `🟢` indicator) that autocomplete the booking form upon clicking.
- **Do** display reservation outcomes as inline tinted callouts (`#f0fdf4` success, `#fef2f2` rejection) with descriptive Lucide status icons.
- **Do** open each view with exactly one Display-sized `h1` (`26px`, 700) in Ink (`#0f172a`), and each card with a Title-sized heading (`18px`, 700).
- **Do** write all user interface copy and conversational replies in formal, institutional, student-facing Spanish ("Disponibilidad y Creación de Reservas", "Mis Reservas / Cancelación").
- **Do** pair action buttons and section headings with Lucide icons (14–18px) for visual recognition.
- **Do** give long-form explanatory copy looser line heights (1.5 in RAG regulation excerpts, 1.45 in chat bubbles).
- **Do** maintain the fixed two-pane layout (260px dark sidebar, independent scrolling main content) tailored for laboratory workstations.

### Don't:
- **Don't** load any external webfonts (`@font-face`, Google Fonts, external CDN links) — hierarchy must stem solely from system font size, weight, and slate tone.
- **Don't** introduce a second accent hue or third gradient; the sidebar logo tile and the chat FAB own the only two gradients in the system.
- **Don't** place resting drop-shadows on cards, tables, or the sidebar — resting elevation is flat by definition.
- **Don't** render raw, high-saturation status colors on plain white backgrounds — always use tinted background pairs with dark matching ink.
- **Don't** use emojis as interface icons in new UI work; Lucide is the official icon set (the `🟢` in hour pills is legacy status text, not an icon pattern to expand).
- **Don't** insert multi-step reservation modals or blocking popups when inline slot selection autocompletes the form directly on the same screen.
- **Don't** offer reservation actions for consultation-only laboratories (*Telecomunicaciones*, *CIM*, *Metal Mecánica*); display the warning badge and consultation note instead.
- **Don't** introduce account/password login screens; authentication is strictly validated via student university code tied directly to reservation records.
- **Don't** adopt Vite starter leftovers: the purple icon in `client/public/favicon.svg` and unused classes in `client/src/App.css` are extraneous artifacts outside this design system.
