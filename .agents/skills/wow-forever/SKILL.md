---
name: wow-forever
description: Research, optimize, and plan gameplay for World of Warcraft: Forever (1.60.1 / Classic+), including efficiency-first leveling routes, parallel profession progression (Skinning/Leatherworking), talent builds, datamined items/recipes/camps, and PvP realm survival. Use whenever the user asks about WoW Forever quests, leveling, professions, talents, gear, patterns, or economy.
---

# World of Warcraft: Forever Research & Optimization

Use this skill whenever researching or optimizing gameplay for **World of Warcraft: Forever** (Blizzard's standalone Classic+ branch, client build `1.60.1.*` / Interface `16001`, level 60 cap).

## 1. Load & Sync Character Profile (Task-Conditional)

1. **Read Local Profile:** Resolve this skill directory through any symlink to its repository location and read `../../../.local/system-context/wow-forever-profile.md` (following [`system-context`](../system-context/SKILL.md)). If it does not exist yet, consult [references/character-profile-template.md](references/character-profile-template.md) and confirm the character's class, race, level, server ruleset, professions, and priorities.
2. **Run Only the Live Syncs Needed for the Question:**
   - `python3 <skill-directory>/scripts/wow_forever_query.py sync-character` — when current level, equipped gear, specs, or profession ranks affect the answer (uses official Battle.net Forever API `profile-forever-{region}` + local `Questie.lua`).
   - `python3 <skill-directory>/scripts/wow_forever_query.py questie-status` — when planning quest routes or rebuilding the guide (imports completed `["complete"]` and active `["journey"]` quest IDs from `Questie.lua`).
   - `python3 <skill-directory>/scripts/wow_forever_query.py ah-prices` — **only** for crafting, buying, profession leveling, or economy questions (uses official Battle.net Forever AH API `dynamic-forever-{region}`).
   - All live sync commands (`sync-character`, `questie-status`, `ah-prices`, and `render_master_guide.py`) log snapshots to `.local/system-context/wow-forever-sync-history.json` with file locking and 5-minute coalescing (`--no-record` for dry runs). Prefer these scripts over ad-hoc `curl` calls so sync history stays consistent. Fall back to `wow-forever-profile.md` if live sources are unavailable.
3. **Persist State When Changed:** When the user reports (or a live sync detects) a new level, profession rank, talent respec, or gear milestone, update `.local/system-context/wow-forever-profile.md`. No end-of-session re-sync is needed if nothing changed.

## 2. Query WoW: Forever Live Data (MCP + CLI Helper)

Never rely purely on 2004/2019 Classic memory—**WoW: Forever modifies talent trees, lowers crafting skill requirements by ~25 points, adds the Camping system (`Camp Tent`, `Tanning Rack`), and introduces `Merchant's Favor` vendors and new zones/dungeons**. Verify Forever-specific facts against live sources:

- **Native MCP Tools (Preferred When Registered):** Use the registered **`everloot`** (talents, profession paths/thresholds, realm AH market values, item/NPC/quest pages, blue posts/recent changes) and **`wowdb`** (datamined DB2 items, recipes, spells, quests, camping stations) MCP tools directly via their schemas.
- **Bundled CLI Helper (Fallback & Batch Queries):** When MCP tools are unavailable or you want parallel compound queries across Azeroth DB, Everloot, and Polestar in one command:
  ```bash
  python3 <skill-directory>/scripts/wow_forever_query.py search "Deviate Scale" --kind recipe
  python3 <skill-directory>/scripts/wow_forever_query.py entity "/forever/professions/leatherworking/deviate-scale-belt"
  python3 <skill-directory>/scripts/wow_forever_query.py talents druid --tree "Feral Combat"
  python3 <skill-directory>/scripts/wow_forever_query.py beasts --zone darkshore
  python3 <skill-directory>/scripts/wow_forever_query.py ecosystem
  ```

## 3. Efficiency-First Leveling & Parallel Profession Methodology

When optimizing for **pure leveling speed to 60 with parallel Skinning & Leatherworking**:

1. **Zero-Detour Beast Quest Loops:** Prioritize quest clusters targeting skinnable beasts (each kill yields quest progress + XP + Skinning + LW mats). Avoid low-drop non-beasts unless they sit inside a dense hub chain or reward a major upgrade.
2. **Exploit Forever's Camping System & Merchant's Favor:**
   - **Camp Tent (`/forever/camping/camp-tent`, LW 20):** 5 Light Leather + nearby Basic Campfire (1-hr shared cooldown) grants up to **5% of a level in Rested XP** (+10% kill XP) whenever Rested XP < 5%.
   - **Tanning Rack (`/forever/camping/tanning-rack`, LW 140):** Replaces Camp Tent and is required for many 125–225 recipes, *Cured Rugged Hide*, and specialization patterns (blueprint drops from **Razorclaw the Butcher** in *Shadowfang Keep*).
   - **Merchant's Favor (Currency `3402`, BoP):** Earned by turning in stocked tradable **Waylaid Crates** to **Marcy Baker** (Redridge `/way 9.5, 71.0`; `15` Favor raw / `30` crafted) and spent at **Daniel Stitchsong** (Redridge, Alliance) or **Pawani** (Crossroads, Horde). Check DB2 binding first—some Forever patterns are BoE on AH (0 Favor) while others are BoP for Favor.
3. **Account for Forever's -25 Leatherworking Skill Shift:** Trainer LW recipes are taught and turn grey ~25 points earlier than in 2004 Classic. Plan trainer transitions around hitting 50–75 (Expert: **Telonis**, Darnassus for Alliance) and 125–150 (Artisan: **Drakk Stonehand**, Aerie Peak for Alliance).
4. **Class-Aware Travel, Craft-vs-Buy & Quantitative Gear Upgrades:**
   - Leverage class teleports, hearthstone positioning, and Forever talent power spikes (check live `everloot.talent_tree`) before recommending slow travel.
   - Before recommending a craft, leather conversion (`4× Light → 1× Medium`, `5× Medium → 1× Heavy`), or pattern purchase, compare live AH material cost (`ah-prices`) against finished buyout (including 5% AH cut and pattern ownership).
   - Evaluate gear upgrades quantitatively against live equipped stats and the character's role weights in `wow-forever-profile.md`, distinguishing **solo leveling XP/hr** from **Level 60 raid BiS**.
   - On PvP servers, favor beast pockets off main roads and use class stealth/escape tools.

## 4. Future Skill & Ecosystem Discovery Protocol

Because *World of Warcraft: Forever* is an actively evolving Classic+ branch:
1. Periodically run `python3 <skill-directory>/scripts/wow_forever_query.py ecosystem` (or call `everloot.ecosystem_projects` and `everloot.recent_changes`) and search GitHub/skill registries for new `SKILL.md` packages, MCP servers, or simulation repositories (`wowsims/forever`, `fitzforge/polestar`, `alcaras/forever-ref`, `thott-bot/wow-forever-ai-mcp`, `Geraldlol/witchcraft`, `BradGroux/wow-forever-mission-control`).
2. Whenever a new community research skill, MCP server, or datamining tool for *WoW: Forever* is discovered:
   - Evaluate its capabilities and safety.
   - Record its source URL, version/commit, date, borrowed concepts, and re-evaluation triggers in [references/upstream.md](references/upstream.md).
   - Integrate its workflow or endpoint into this skill (`SKILL.md` and `scripts/wow_forever_query.py`) and register new verified MCP endpoints if requested.

## 5. Deliverable & Completion Workflow

- **Clarifying Questions First:** If critical context is missing (e.g., unknown current zone, profession rank, or dungeon group availability), ask concise clarifying questions (stating a recommended default first).
- **Data-Driven HTML Master Guide (For Full Planning / Guide Updates):** When completing a full leveling, profession, or gear planning pass (or refreshing the living guide), rebuild and open the 4-tab Master Guide in Firefox via `python3 <skill-directory>/scripts/render_master_guide.py --open` (pass `--no-record` for UI-only dry runs; uses a stable numberless filename per `wow-forever-profile.md` so bookmarks stay valid). For quick single-fact questions (e.g., checking one recipe or talent), answer directly in a concise Markdown table without rebuilding the full HTML guide unless requested.
- **Conversational Output:** Keep chat output concise—provide a structured Markdown summary table and, when a report was generated/updated, a clickable `file:///` link.
