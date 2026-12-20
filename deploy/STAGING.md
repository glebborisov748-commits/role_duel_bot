# Separate test bot

Production continues running its current release while a separate deployment runs the candidate commit. A branch or a maintenance toggle alone does not create this isolation.

1. Create another bot with BotFather. Keep its token in the hosting secret store, never in git or chat.
2. Deploy the candidate branch to a second service/domain. Use a separate persistent volume named `data-staging`; never mount the production data volume or import real user data.
3. Set the variables shown in `staging.env.example`. `STAGING_BOT_TOKEN` and `STAGING_WEBAPP_URL` are mandatory and must differ from production credentials. The same provider account may be used deliberately; AI/image requests still cost money. Telegram invoice creation is blocked.
4. Start with `RD_ENV_FILE=/path/to/.env.staging python app.py`, or supply variables directly in the second service. Chief admin has access; add other testers via `STAGING_TESTER_IDS`.
5. Grant test resources with chief-admin commands. Check two-player rooms with two allowed test accounts. Check the maintenance mini-game using `/tehwork preview on`; `/tehwork preview off` exits without affecting anyone else.
6. After validation, promote that exact commit to production. Preserve and back up production storage. Keep the test service separate after promotion.

For the current repository, pushing `main` may trigger the existing production host. To test a future candidate first, deploy its feature branch to the staging service and promote only after checking it there.

A hosting outage cannot serve a maintenance page from the failed host. An independent status page requires another service/domain. No hosting deployment or second Telegram bot has been created by adding this configuration.

## Live model selection

On the first deployment of model routing, normal chat is pinned to the tested
`deepseek-v3.2`, including deployments with an old `AI_MODEL` environment value.
An explicitly set `INTIM_MODEL` is migrated for scenes; otherwise scenes follow
normal chat. Afterwards both choices live under `__settings__.ai_model_routes_v1`
in the existing persistent data store, and subsequent deployments preserve them.
Use the chief's private `/ai_models` menu or `/ai_model chat ID` and
`/ai_model hot ID`. `/ai_model hot same` makes scenes follow normal chat.
These settings take precedence over legacy environment values. Staging and
production use their separate data stores and must be configured independently.

Changing a selection only reads the provider catalog and saves the chosen exact
ID; it does not send a paid completion. The next request uses the new selection.
In-flight responses and their repair/retry requests stay on the original model.
A missing model fails through the existing error handling instead of silently
switching to another model/provider. The menu does not make guarantees about a
model's output policy, narrative quality, latency or price.

## Panel and publication

Deploy the `staging` branch to the separate service and connect the new testing bot's Main Mini App in BotFather. The owner opens `/dev` or `/admin_preview` in that bot. In the team panel, use a Telegram ID to assign or revoke staff access on the test service. For a first boot, `STAGING_TESTER_IDS` can provide an initial allowlist. An explicit role removal in the test panel overrides this list for that account.

To enable **Опубликовать проверенную сборку**, store `RD_RELEASE_TOKEN` on the test service with repository-scoped GitHub Actions write permission. If the deployment omits `.git`, configure `RD_BUILD_SHA` from the exact checkout used for the build on every redeploy. The panel displays this revision. Leave publication disabled if the host cannot supply a reliable build SHA.

The button requests `promote-staging.yml` on `main`. The workflow updates `main` only when the running revision matches the `staging` branch tip and GitHub accepts a fast-forward. Check its result from **Журнал публикаций**. Configure the production host to deploy changes to `main` for automatic publication after the workflow finishes. A queued workflow does not confirm deployment. If the host uses manual deployment, rebuild it after the workflow succeeds. User data is never copied between services by this workflow.
