# Separate test bot

Production continues running its current release while a separate deployment runs the candidate commit. A branch or a maintenance toggle alone does not create this isolation.

1. Deploy the `staging` branch to a second service and HTTPS origin. Mount a separate `data-staging` volume and use `deploy/staging.env.example`.
2. In the staging service, set the existing bot's `BOT_TOKEN` in the secret store. `staging-web` serves HTTP only. The production process continues to handle Telegram messages and menus.
3. Set `RD_TEST_MINIAPP_URL` to the staging origin in the production service. Redeploy it from `main`. In the same bot, run `/testapp` or open the test entry from `/admin_preview`.
4. Use `STAGING_AI=mock` for interface checks without an AI key. For real chat, set `STAGING_AI=live` and store `PROVOD_API_KEY` on the test service. Real requests are billable. The test service blocks payments and outbound Telegram messages apart from the private deployment notice to the chief administrator.
5. In the test panel, grant access and resources. Use the publishing button once the running revision has been tested. The publisher moves code only.

For the current repository, pushing `main` may trigger the existing production host. To test a future candidate first, deploy its feature branch to the staging service and promote only after checking it there.

After the first start with the notifier and on each new build, the service sends **Бот обновлён** privately to the chief administrator. The notice reports the deployment branch and the running commit or build ID. In shared-bot mode, staging and production notices can arrive in the same Telegram chat and are labeled separately. The persistent data volume records delivery, so restarting the same build does not repeat the message.

A hosting outage cannot serve a maintenance page from the failed host. An independent status page requires another service/domain. No hosting deployment or second Telegram bot has been created by adding this configuration.

## Отдельный Telegram-бот VibeSort

Разворачивай ветку `staging` с `RD_DEPLOYMENT=staging` и отдельным постоянным каталогом `STAGING_DATA_DIR`. Секреты тестового бота задаются через `STAGING_BOT_TOKEN` или через выданный хостингом `BOT_TOKEN` вместе с числовым `STAGING_BOT_ID`. Адрес `STAGING_WEBAPP_URL` должен указывать на HTTPS-домен тестовой службы.

В личном чате с самим VibeSort главный администратор выдаёт доступ командой `/staff TELEGRAM_ID tester`. После этого участник может открыть VibeSort и отправить `/start`. В том же боте команда `/staff TELEGRAM_ID none` отзывает доступ. Роли записываются в данные тестового бота. Если роль выдали в обычном Role Duel, назначь её в VibeSort отдельной командой.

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

After creating a test character, the owner opens **Profile → Team and development** in the test Mini App. Other participants open `/testapp` in the same Telegram bot. In the team panel, use a Telegram ID to assign or revoke staff access on the test service. Staging admits the owner and accounts the owner assigns as developer or moderator. Assign and revoke those roles through the team panel or the owner’s `/staff` command.

To enable **Опубликовать проверенную сборку**, store `RD_RELEASE_TOKEN` on the test service with repository-scoped GitHub Actions write permission. If the deployment omits `.git`, configure `RD_BUILD_SHA` from the exact checkout used for the build on every redeploy. The panel displays this revision. Leave publication disabled if the host cannot supply a reliable build SHA.

The button requests `promote-staging.yml` on `main`. The workflow updates `main` only when the running revision matches the `staging` branch tip and GitHub accepts a fast-forward. Check its result from **Журнал публикаций**. Configure the production host to deploy changes to `main` for automatic publication after the workflow finishes. A queued workflow does not confirm deployment. If the host uses manual deployment, rebuild it after the workflow succeeds. User data is never copied between services by this workflow.

Each build loads `config/fixed_rules.json` and `config/portrait_safety.json` from its own checkout. Keep those files in the build when redeploying. The publication workflow stops if either file in the tested revision differs from the current `main` version. Treat any production rules change as a separate review. When bringing changes from `main` into `staging`, verify those two files against the previous staging revision before pushing. If running the HTTP-only `staging-web` service, Telegram commands go to the separate polling process.

Both config files can be edited and committed directly on `staging`. Redeploy the staging service to load the updated files. The publication check runs when publishing to `main`.
