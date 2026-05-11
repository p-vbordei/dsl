# Lexicon

## Domain: Industrial Metal Smelting

**Applies when:**
- Project deps include: `pyfoundry`, `metallurgy-sim`, `thermo-py`
- README mentions any of: `smelting`, `furnace`, `ferroalloy`, `slag`, `tapping`
- File extensions present: `.mat`, `.alloy`, `.heat`
- Directory names contain: `smelter/`, `furnace/`, `casting/`
- Explicit override: `domain: smelting` in project `CLAUDE.md`

### Furnace operations

| Term | Definition | Aliases to avoid |
|------|------------|-------------------|
| **Heat** | A single batch of molten metal produced in one furnace cycle. | run, batch, melt |
| **Tap** | The act of opening a furnace to drain a **Heat**. | drain, pour |
| **Charge** | The raw material mix loaded into a furnace before a **Heat**. | feed, load |
| **Slag** | The non-metallic byproduct that floats on top of a **Heat**. | dross (different — dross is on cold metal) |

### Products

| Term | Definition | Aliases to avoid |
|------|------------|-------------------|
| **Ingot** | A solidified casting of a **Heat** for downstream processing. | bar, billet (different shapes) |
| **Ferroalloy** | An iron-based alloy intentionally combined with another metal. | master alloy |

### Relationships

- A **Charge** produces one **Heat** per furnace cycle.
- A **Heat** is **Tap**ped into molds to form **Ingot**s.
- Every **Heat** generates **Slag** as byproduct.

### Flagged ambiguities

- `pour` was used to mean both **Tap** (intentional furnace drain) and accidental spill — keep them separate; a spill is a `breakout`.

### Example dialogue

> **User:** What's the carbon target on the next **Heat**?
>
> **Domain expert:** We're aiming low — under 0.15% — so the **Charge** is going to be heavy on scrap with minimal coke. Watch the **Slag** chemistry during the **Tap**, that's where the carbon escapes if we overshoot.

---

## Domain: Personal Cookbook

**Applies when:**
- README mentions any of: `recipe`, `ingredient`, `meal plan`, `pantry`
- File extensions present: `.recipe.md`
- Directory names contain: `recipes/`, `cookbook/`, `meal-plans/`

### Core entities

| Term | Definition | Aliases to avoid |
|------|------------|-------------------|
| **Recipe** | A reproducible procedure for one dish, including **Ingredient**s and steps. | formula, instruction |
| **Ingredient** | A single named input to a **Recipe**, with quantity and unit. | item, component |
| **Meal Plan** | A scheduled set of **Recipe**s across a date range. | menu, schedule |

### Example dialogue

> **User:** When I duplicate a **Recipe** for a smaller batch, do the **Ingredient** quantities scale automatically?
>
> **Domain expert:** Yes — the scaling factor lives on the **Recipe** itself; **Ingredient**s store base quantities and render at the scaled amount.
