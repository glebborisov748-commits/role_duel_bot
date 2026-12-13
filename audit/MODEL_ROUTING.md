# Model routing — December 11, 2026

Normal chat now uses `z-ai/glm-4.5-air`, a low-cost general model found in the
provider catalog used by the existing model comparison. The saved
`2026-12-13-glm-air` profile migrates existing chat selections once on startup;
later administrator selections persist across restarts. Explicit scene selections
are retained. This workspace has no provider key, so the model change has not been
live-tested here. The Nov 23 catalog snapshot listed GLM 4.5 Air at 16.43 RUB/M
input and 90.36 RUB/M output, versus 14.80 and 49.34 for the previous Qwen route.
It is close in input cost but output tokens cost more; check the current catalog
and run the existing synthetic comparison before making a firm quality claim.

Chief-only controls, in the chief's private bot chat:

- `/ai_models` — current settings, separate chat/scene picker and inheritance button.
- `/ai_model chat ID` — set normal chat from the live provider catalog.
- `/ai_model hot ID` — set the scene route independently.
- `/ai_model hot same` — follow the normal-chat route.

Catalog lookup accepts exact IDs/canonical slugs only, rejects unavailable or
ambiguous entries and does not submit completions. Paginated picker callbacks
contain short session tokens rather than potentially overlong provider IDs.
Expired/stale menus and non-chief/group callbacks cannot change the settings.
Choices persist in the existing data store; a failed save restores the previous
in-memory selection. Already-running requests retain their original model for
language-repair and timeout retries. There is no automatic upgrade/fallback to a
different model when a pinned ID fails.

Validation: offline regression suite plus `tests/check_model_routing_runtime.py`
for real dispatch, legacy-environment migration, independent routes, JSON
persistence, picker pagination, authorization/stale-menu guards, selection without
paid requests, missing-model failure, and model changes during repair retries.
Live Provod completions and production hosting are not exercised from this workspace.

Results: 235 offline unit regressions passed. Both the model-routing runtime
check and the existing benchmark-command runtime check passed with mocked
providers, including 24 fake benchmark completions and no live paid calls.
