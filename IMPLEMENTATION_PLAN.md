# Latest checkpoint — contextual outings and initiative, 3 December 2026

- Twelve generated realistic ordinary-location backdrops: street, cafe, park, museum, rock concert, Paris riverside, visiting/living room, restaurant, beach, forest, cinema and rooftop. Backgrounds load only for known meetings or travel, fade softly, and stay dimmed behind readable chat bubbles. Remote chat retains its usual background.
- Explicit ordinary invitations create inline outing choices under the matching latest character message. Ordinary explicit alternatives produce 2–8 reply buttons; typing remains available. No extra model call is made for menu extraction. Parsing is bounded and conservative, so implicit/ambiguous invitations may not create buttons. Quoted narration alone is not treated as a choice.
- Outing choices show fictional travel duration before starting: street 45s, cafe/visit 60s, park/restaurant 90s, museum/concert/cinema 120s, forest 150s, beach 180s, terrace 75s, Paris 900s. These are game durations, not real travel estimates.
- `/api/app/journey` authenticates the user and validates the current proposal and destination. “Later” saves a proposal; “Now”/resume starts a durable server-clock journey. Reloads and restarts preserve progress. The server alone confirms arrival, changes location and creates one arrival notice. Cancellation saves the proposal for a fresh later departure. Trip actions never spend currency/energy or grant tickets/gifts.
- Messaging remains available in transit. Prompt context states that the trip is ongoing and prevents claiming arrival early. Existing explicit-arrival text shortcuts cannot bypass an active trip.
- All existing level/error/info notices use a single dismissible top notification queue. Messages are shown one at a time with bounded duplicate suppression. Companion outreach in the active chat appears as a message without repeating its text in a banner; other sections can show the preview.
- Context-based companion initiative is at most once per 24 hours, daytime in the bot timezone, after at least six idle hours and with per-conversation limits. The model may skip without sending a generic greeting. A reserved job discards stale results if the user replies; delivery failures release the reservation. Active-app users receive history/in-app notification only; absent users receive the normal Telegram delivery. All opt-out controls remain honored. Real provider output quality and production Telegram delivery were not exercised locally.
- Gift purchases, entitlements, prices and reactions were deliberately left unchanged. Gift ideas were discussed only; no new gift mechanics were implemented.

Validation: 289 unit tests; signed two-user journey API checks covering forged/stale/replayed offers, client time injection, persistence/reload, one-time arrival, deferred resume and unchanged balances/inventory; mocked initiative delivery tests for SKIP, online/offline, daily limit, stale context and failure; mobile browser checks at 320/390/430 px for inline choices, progress/reload, changing backgrounds, queued notices, actual selected reply and all twelve image decodes; mixed tutorial regression.

Earlier checkpoints below are historical.

# Current checkpoint — 3 December 2026

- Replaced curtain/podium UI with a full-width photo card, clear pending/error states and the existing explicit paid-generation button. Shared photo viewer supports bounded pinch/pan, wheel and double-tap zoom, Escape and a translucent close button.
- Farm cards use normal vertical layout instead of overlapping positioned text. Small fertilizer dock opens its supply menu; per-plant use is a compact icon. Tested full five-slot layouts at mobile widths.
- Store cards keep separate item art. Rain outfits have new clothing-only illustrations; police cards reuse isolated product art. Accessories filter only includes accessory slots, excluding outerwear; qipao remains a full outfit.
- Separate white/black SVG chess pieces and neutral light/dark board resist global theme colors. Generated illustrations and compact layouts improve ordinary board-game menu cards.
- Keyboard focus softly blurs messages/header (0.55px). A transparent dismiss control replaces navigation while typing; blank-area taps/downward swipes also dismiss. Composer remains sharp. Idle can motion has a delayed phone/shake caption, removed during interaction.
- Subtle purchase edge glow and soft coin chime; main/shop/work resource counts animate for 650ms. All new motion respects reduced-motion settings. Wheel has a brief start wobble, air effect, quiet result tones and slow button sheen. One 150-XP sector was replaced by capped +25 water/+20 satiety sectors with the same combined weight.
- Hidden collection/favorite UI and rejected corresponding purchase/favorite requests. Existing inventory is retained; collection context is removed from normal chat.
- Optional compact context purchases use actual store prices for water/snacks, selected ordinary clothing and flowers where available. No automatic purchase or paid request.
- New builder replaces format choice with a bounded acquaintance background. New acquaintances start with a short introduction; background does not grant relationship XP. Explicit cafe/park/visit arrivals switch to meeting UI and hide messaging receipts/presence; suggestions alone do not teleport. Legacy face-to-face conversations remain compatible. Returning to chat is explicit.
- Optional wheel outreach: daytime only, at least three days between wheel reminders, no wheel reminders after three days away, no missed-reminder backlog. Optional pushes share a two-day quiet period. Companion follow-ups honor opt-out for everyone, start after 12h inactivity, and permit at most two per unchanged conversation (second at least four days later), without guilt or purchase pressure.
- Chief private `/photos off reason` and `/photos on` pause/resume new photo requests independently of maintenance. No credit reservation or new photo-only invoice while paused; native precheckout is blocked too. Existing entitlements remain. Already-running jobs can finish.
- Photo-reference extraction uses higher-detail vision input and bounded visible facial features (eye shape, brows, nose, lips, jaw) in addition to prior fields. Editable review explains uncertainty; free-form provider instructions/identity text remain excluded. This remains text-described appearance, not an image-reference identity adapter or a guarantee of matching likeness.

Validation: 278 unit checks; signed farm/Stars fulfillment/refund/replay/reference tests; chief photo-pause API and native precheckout checks; mobile browser checks at 320/390/430 px for layout, five-slot farm, zoom, keyboard, actual chess pieces, optional purchase, meeting transition and photo pause; mixed tutorial regression; interpolated counts and a real local free-wheel result. Providers, Telegram delivery and payment calls are mocked. Live vision/photo quality, physical-device gestures and sound listening remain unverified.

Excluded/deferred: erotic prompt restoration, paid support queue acceleration (no price/terms selected), premium text-model comparison (budget unanswered), SBP/cards and independent hosting. DeepSeek V3.2 remains unchanged. Scene photos retain non-explicit constraints and better preserve ordinary location words; erotic text is not forwarded as an image prompt.

Previous checkpoints below are historical.

# Tutorial and mobile fixes — 24 November 2026

Validation: 272 unit tests; mobile tutorial and composer/catalog checks at 320/390/430 px; signed support lifecycle tests including owner-only reopening, persistence and replay prevention. Telegram delivery and image generation use local mocks.

- Tutorial permits only the current action and its own controls. Capture guards also cover same-origin embedded sections and keyboard/focus interaction; explanation steps cannot trigger highlighted purchases or navigate away. Closing the tutorial restores ordinary interaction.
- Smaller anchored finger with a light tap halo. Daily-quest step highlights a single quest; highlight and teaching card respect the visible viewport, Telegram safe area and bottom navigation.
- Store product cards use the existing isolated item art again. Whole mannequin views remain in fitting. The equipped cap has an explicit headwear-preservation instruction in image prompts; a mock provider verifies delivery of that instruction, not real image-model compliance.
- Keyboard-hide control sits above the composer, outside multiline text. Removed the broad animated hero sheen while retaining subscription styling.
- Delivered support replies include an owner-only “Проблема не решена” button. Reopens once into the current queue, retains the issue text and subscription priority, merges with an already active request, and persists replay protection. Paid queue boosts remain unimplemented because price/terms were not selected.

# Current checkpoint — 24 November 2026

Completed and locally verified in this stage:
- Farm: strawberry, chili, pineapple and mango; lateral water splash; one targeted fertilizer charge for 2000 bucks or 5 Stars. It halves the selected plant's remaining time once; the two-hour stock timer starts on use. Chief Work sandbox has isolated instant-ready/restock and simulated Stars controls.
- Wardrobe: the complete generated wearable catalog from the previous stage, plus crimson curtains and podium around the existing paid photo-generation action. Pending reveal follows the real job; failures retain the existing refund handling.
- Subscriber photo reference: upload, bounded visible-feature extraction, editable review and explicit apply. No automatic character photo generation or photo-credit spend. The bot does not persist raw reference photos. Three analysis attempts per day; drafts expire after 15 minutes. Provider processing is still external.
- Level-9 verified adult collection: one-time bucks purchases and one favorite gift. Normal chat receives neutral owned-gift context. No detailed toy-use scene mechanic was added. Product cards show generated closed packaging with an explicit caption because the image generator rejected actual toy illustrations.
- Chat presence: offline/gray dot after 15 seconds of inactivity; a delayed return online after a new message, 3.2-second closed-eye phase, then read/typing stages. AI requests start immediately; only a fast reply's display is held until 4.8 seconds. Reused message nodes, reserved receipt space, stable textarea sizing and stale-poll guards reduce sending jitter and preserve manual scrolling.

Validation: 270 unit checks, signed local API/payment-replay/refund/sandbox tests and mobile browser checks at 320/390/430 px. Local payment and vision tests use mocks; production Telegram payments, live vision-provider compatibility and physical-device motion remain unverified.

Vision configuration: `VISION_MODEL` defaults to `gpt-4o-mini`. The chief can set an exact provider catalog ID with `/photo_model ID` without restarting. This is independent of the DeepSeek V3.2 text route. The general message handler now excludes slash commands so later admin handlers can receive them.

Still pending: paid comparison of additional text/scene models (the budget question is unanswered), choosing a premium scene model, and public release/review of the chief-only Work preview. DeepSeek V3.2 remains selected. SBP/card integration is excluded from this stage. A separate staging deployment/outage host remains optional infrastructure work.

The sections below are historical snapshots; their pending lists do not override this checkpoint.

# November 24 update

- DeepSeek V3.2 is pinned for normal chat. Chief-only `/ai_models` switches normal and scene models independently without restart; a new premium scene model is still unselected.
- Shop savings/countdown, support queue, creation accessories and chat-motion fixes are delivered; 16 generated whole mannequin images were added.
- Small work games and order bonuses are ready in the chief's isolated Work preview: Mosaic, Finds depot, generated basket, freeze icon/effect, and an eight-second wider-basket bonus. Public release is off until `/work_release on`. `/test_mode on|off|reset` controls the separate work profile; no second bot is needed for these feature/data checks. Shared code/hosting remain shared. See [work preview details](audit/WORK_V2_PREVIEW.md).
- Next work: four-lane courier overhaul, then farm crops/splash/fertilizer, wardrobe curtains/fitting, and subscriber photo-to-character creation. Premium scene-model testing remains a separate task. A fully independent staging deployment/outage page is optional infrastructure work, not required for the current Work preview.

The older checklists below record previous stages and their limits.

# November 23 scope update

The November 18 checklist below is historical. Current behavior and limits are recorded in [the first-pass audit](audit/NOVEMBER_23_FIRST_PASS.md).

Completed in this pass: room joining, death recovery, action-based onboarding, can proportions/shorter pull/delayed gestures, message flash/desktop width, currency/avatar shortcuts, single 48-hour calendar offer, compact doorless wardrobe, starter/base clothing (including the final white male T-shirt correction), replacement police keys, level-9 preview-only toys catalog, two classic wire variants, admin help and isolated staging setup.

The first model comparison has been reviewed and normal chat is pinned to DeepSeek V3.2. `/ai_models` switches the saved chat/scene routes. Further scene-model comparison remains pending; see [comparison workflow](audit/MODEL_COMPARISON.md).

Next agreed stages, still outstanding:
- Compare additional scene-model candidates against the selected DeepSeek V3.2 baseline: Russian quality, context, latency and cost.
- Optional independent staging/outage hosting. Current Work testing already uses a chief-only data sandbox and feature flag in the existing bot.
- Publish/review the delivered Mosaic/depot and basket/freeze/wide-bonus preview. Next: four-lane courier intersections, pedestrian crossings, speed rules, varied hazards, deliveries/tips and generated city art.
- Add crops, a lateral droplet splash and single-plant fertilizer with a use-triggered two-hour refill and optional 5-Star purchase.
- Build the crimson curtain/podium generation scene, expanded coherent whole-look art and better underwear/accessory fitting. Add further adult-shop wearable accessories.
- Deliver recognizable neutral product cards for the toys catalog after an allowed art approach is available; define toy interactions before enabling any purchases.
- Subscriber-only appearance extraction from an uploaded photo plus editable description.

---

# Approved release plan — 2026-11-18

The user authorized implementation and pushes in stages. Preserve existing purchases and progress.

## Stage 1 — purchases, photo entitlements and chat
- [x] PRO 120/350 RUB (300 RUB launch promotion until December 2); SUPER PRO 270/800; ELITE 650/2000.
- [x] Included weekly/monthly photos 10/45, 20/90, 45/200. Purchased credits never expire; subscription grants expire independently.
- [x] Existing subscribers prorated on migration; old paid avatar attempts preserved; one free trial per account.
- [x] Packages 1/5/15 for 10/45/120 Stars; scene 15 Stars, scene + photo 25 Stars.
- [x] Shared first subscription bonus: 1000 bucks + 2 scenes, no energizers.
- [x] Separate purchases screen from Profile, also reached from camera when empty.
- [x] Independent 72-hour cooldowns for all three bucks exchange items.
- [x] Channel quest: server membership check, once-only 500 bucks + 1 photo + 1 scene.
- [x] Photo loading placeholder, reveal animation, full-screen photo viewer; compact reactions and visible premium notice.
- [x] Shorter message flight, independent send-button balloon, slower neon.
- [x] Starter suggestions only; context/personality/intimacy followups with quiet hours and opt out.
- [x] Admin broadcast with preview and confirmation; setlevel command.
- [x] Interactive energizer opening; recorded single water drop.

## Stage 2 — wardrobe
- [x] Generated wardrobe and photo product art atlases; source images preserved.
- [x] Catalog art, no-cost fitting display, explicit 1-credit character preview.
- [x] New catalog item equipping with ownership/level validation and compatible clothing facts.

## Stage 3 — work and games
- [x] Standalone archaeology expeditions: server-owned random loot, risk/cash-out, upgrades/tools.
- [x] Courier inertia, varied hazards, delivery at rest, gestures only.
- [x] Connect cables and separate timed cut-one-cable challenge.
- [x] Daily crop demand and coherent farm scale.
- [x] Wheel rewards, transparent probabilities, photo attempts, animation/sound polish.
- [x] Unified game chrome, more strip-game clothing, online selectable player skin.

Paid provider jobs, real Telegram payments and production notifications are not exercised in local tests.

## Implementation notes
- Promotional PRO price is 300 RUB / 250 Stars until 2026-12-02 (configurable PRO_PHOTO_PROMO_UNTIL); regular 350 RUB / 292 Stars. Other monthly Stars: 667 / 1667; weekly: 100 / 225 / 542. External USD metadata follows the existing 70 Stars/USD catalog convention; payout economics still require actual merchant data.
- Fitting uses generated product layers on a tailor stand. It is explicitly approximate; only the confirmed one-credit button submits a character image request. Clothing purchases, selections and skin choices submit no provider jobs.
- Archaeology is separate from hacking. It has server-owned hidden finds, tools, durable upgrades, run upgrades, cashout and a 60-second rest. Eight-layer expedition cap bounds loot growth.
- Lockpick no longer appears in newly selected hacking rounds; old code remains for client compatibility. Connection and timed cutting are separate tasks.
- Daily crop +50% value is locked at planting, so midnight cannot remove the advertised bonus.
- For the tested SUPER PRO luck state, the wheel awards 0.0783 photo attempts/spin in expectation: about $0.00313/spin at $0.04/photo. This excludes other rewards, text costs, fees and hosting. Exact current chances are displayed.
- Player skins are ready-made portraits shared through the authenticated room state; the opponent never receives private hidden moves.
- Broadcast: /broadcast → send content → preview → explicit Send. /cancel_broadcast cancels a draft. /setlevel ID_or_@username 1–10 adjusts intimacy XP. Existing /grant ID_or_@username energizers AMOUNT remains available.
- Water-drop recordings: CC0 Water drops by CeoxBlackj; provenance in assets/audio/SOURCES.md. Audio cache version updated.
- Release verification: 119 unit tests, real signed API integrations with fake accounts and providers, JavaScript syntax checks, mobile 320/390/430 smoke checks. Production hosting restart, real invoices, paid provider jobs, motion permissions on physical iOS devices and a live broadcast were not exercised.

## Follow-up — mining and daily rotation (implemented)
- Standalone mine with ore veins, gas, ventilation, pickaxe upgrades and persistent cargo.
- Three active works daily, common schedule, 00:00 Moscow reset; farm is always open.
- Same-day quest migration, server-side income gates and recovery of old cargo.
- Multi-slot outfits with visible locks and server validation; all inventory retained.
- New tests: tests/test_mine_rotation.py, tests/check_mine_rotation_runtime.py, tests/check_mine_rotation_ui.py.

## 2026-11-24: city courier
- Implemented server-owned four-lane route, speed limits, distinct hazards, intersections and pedestrian crossings. Rare deliveries pay more; weighted tips are credited once.
- Generated 20 city sprites; private scenario controls cover traffic, hazards, deliveries and tips. Chief work wallet remains isolated.
- Independent `/courier_release on|off` rollout, off by default; legacy payout routes reject city-mode requests.
- Verified: 253 unit checks, signed runtime API checks, Chromium mobile 320/390/430 checks (controls, traffic, pedestrians, payouts, scope, rollback). No live hosting assertion.

## 2026-11-24: read receipts and support positions
- Chat receipt sequence: closed eye on send, connecting → online, eye opens/blinks at 750 ms, typing immediately afterwards. Open eye stays until the response; no artificial provider delay. Reduced motion disables blinking.
- Support shows prominent current position, ticket number and subscriber priority. Queue follows current subscription state; claimed requests and the existing 24-hour anti-starvation rule are preserved. Profile polling retains an unsent support draft.
- Verified: 256 unit checks; signed support API (priority expiry, merging, durable delivery, replay prevention); Chromium chat sequence and shop/profile regressions. Dedicated two-session queue browser check covers automatic position updates and draft retention.

## 2026-11-24: practical coaching and clearer work orders
- Replaced the seven navigation-only tutorial steps with 17 compact explanation/action steps: shop drinks and effects, work/farm, actual free equipment selection, separate photo cost, daily quests and support. Explanations have Next; actions wait for real clicks. Equipping advances only after the wardrobe API succeeds. Missing/unavailable controls offer a step skip. Closing/completing persists tour_seen; the final invitation to chat does not require sending a message.
- Mild dimming on action steps and light blur on explanation steps, with a clear cutout around the target. Cursor coordinates follow actual DOM/embedded iframe controls and the visual viewport; a registered generated hand replaces arrow sprites.
- Energizer is about 15% larger on mobile, preserving proportions and its lower placement. Idle wobble/hop cues alternate with faded hand demonstrations; there is no phone glyph inside the can. Interaction hides the guide; swipe has a blue/lilac trail, pull targets the ring. No energy is consumed until actual opening.
- Mosaic uses a generated panel commission/reference; warehouse uses generated carton states, explicit batch risk, current pay, steps and a finish/collect action. Existing authoritative payouts, chances and rollout remain intact.
- Validation: 256 unit checks; `tests/check_coaching_browser.py` passed at 320/390/430 (Next/action alternation, embedded controls, starter-only free equip, receipt success, no forced message/spend, target geometry, separate fading energy hints, actual opening); `tests/check_work_v2_browser.py` passed (commission layout, authoritative puzzle/warehouse payments, replay, legacy rollback and sandbox balance).

## 2026-11-24: complete mannequin wardrobe catalog
- Covered every wearable (96 catalog keys / 133 supported sex-item pairs) with a generated whole mannequin preview, including hats, glasses, neck/ear/wrist accessories and individual clothes. Added two covered neutral bases. Source-cell mappings and reproducible exports are in fitting_catalog.json / scripts/export_fitting_catalog.py.
- New pictures appear both on the fitting mannequin and in shop cards, including before purchase; tapping a clothing card image opens the larger picture. Four groups and batches of eight keep the owned-looks gallery compact; Show more adds eight.
- Catalog item previews equip only that item and preserve current clothes; complete sets retain atomic replacement. Ownership, gender, relationship-level and family-friendly restrictions still run on the server. Mannequin previews spend no bucks, energy or photo attempts.
- All body-only prepared looks use the new catalog views. Mixed layers now inherit the target mannequin's body alignment as well as accessory alignment. Arbitrary combinations are assembled from layers; exact prepared looks remain whole generated images.
- Validation: 262 unit checks; both-sex 320/390/430 browser checks, groups/pagination, enlarged shop images, merged accessory equip, unchanged wallets/photo credits and actual browser decoding of all 135 display assets; independent alpha/registration inspection of all 135 assets. Tutorial integration checked separately before push.
