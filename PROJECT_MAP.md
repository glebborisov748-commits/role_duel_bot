# Карта проекта Role Duel

Срез GitHub на момент составления карты: `staging` — `c35a9a1`, `main` — `e97dc66`. Хэши ниже показывают, где находится код. Запущенную сборку сверяй по уведомлению «Бот обновлён» или по ревизии в тестовой панели. Версии на BotHost и реальные платежи при составлении карты не проверялись.

## Как продолжить работу

1. Прочитай этот файл и проверь `git status --short --branch`. После `git fetch origin` сравни `origin/staging` и `origin/main`. У веток разная история. Для задачи на `staging` с занятыми локальными файлами возьми отдельный worktree от `origin/staging`.
2. Договорённость с владельцем: сначала коротко перескажи, какие изменения сделаешь, и дождись подтверждения. После подтверждения внеси изменения, проверь их, сделай коммит и отправь в согласованную ветку. Обычная ветка для проверки — `staging`.
3. После существенной задачи обнови в этой карте статус, следующий шаг и условия проверки. [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md), [UPDATE_NOTES.md](UPDATE_NOTES.md) и [RELEASES.md](RELEASES.md) содержат исторические планы и релизы. Текущее поведение сверяй с кодом своей ветки.

## Где искать код

| Задача | Точка входа |
| --- | --- |
| Запуск бота, страницы и API | [app.py](app.py) — `main()`, `run_webapp_server()`, обработчики aiogram и aiohttp. Mini App открывается через `/app`; основной HTML и часть JavaScript находятся в `APP_PAGE_HTML` в этом же файле. Для авторизации API ищи `resolve_webapp_user`. |
| Чат, старт и оформление | [app.py](app.py) — `app_page_handler`, разметка `.startup` и логика подсказок. Стили и поведение в [night_edge.css](assets/night_edge.css), [chat.css](assets/chat.css), [chat_atmosphere.css](assets/chat_atmosphere.css), [chat_atmosphere.js](assets/chat_atmosphere.js). Лотос — [startup_lotus_night.webp](assets/startup_lotus_night.webp). |
| Магазин, тарифы и эффекты покупок | [app.py](app.py) — `serialize_shop_state`, `perform_webapp_purchase`, `grant_product`. Тарифы и улучшения в [premium_rules.py](premium_rules.py) и [plan_economy.py](plan_economy.py). Интерфейс в [product.js](assets/product.js), эффекты камней в [ui_motion.js](assets/ui_motion.js) и [polish.css](assets/polish.css). Иконки [Stars](assets/icon_star.webp) и [энергии](assets/icon_energy.webp) уже есть в `assets/`. |
| Локации, билеты и погода | [journeys.py](journeys.py) — направления и билеты. [scene_weather.py](scene_weather.py) — серверные условия погоды на открытом воздухе, [weather.js](assets/weather.js) — клиентские эффекты. В [app.py](app.py) ищи `treat_location_lock` для угощений с привязкой к месту. |
| Итоги года | [annual_recap.py](annual_recap.py) — сбор и чтение статистики. [annual_recap.js](assets/annual_recap.js) и [annual_recap.css](assets/annual_recap.css) — экран итогов, вертикальная прокрутка и анимации. |
| Команда, тестовый доступ и релизы | [staff_access.py](staff_access.py) — роли и действия. [deployment.py](deployment.py), [release_control.py](release_control.py), [release_identity.py](release_identity.py), [release_notice.py](release_notice.py) — развёртывание и уведомления. На `main` коммит `e97dc66` добавляет `production_release_notice.py`. |
| Данные и конфигурация | [app.py](app.py) — `sync_data`, `save_data`. Пользовательские данные лежат в `data.json` внутри каталога данных. Правила и конфигурация моделей находятся в [config/](config/), примеры настроек хостинга — в [deploy/](deploy/). |

## Что есть в GitHub

- **Дизайн на `staging`.** `c35a9a1` добавил тёмный сине-графитовый интерфейс, ледяной лотос на загрузке, плавающее поле ввода со снегом при фокусе, зимнюю гирлянду и настройки фона и погоды чата на устройстве. В переписке по умолчанию спокойный фон, фон места появляется при активной локации. Добавлены отдельные изображения для дождливого и снежного парка и зимнего кафе.
- **Подписки на `staging`.** `cc7de7c` добавил тёмные трещины и отдельные блики по тарифам. В `c35a9a1` есть дополнительные правки анимации и её таймингов. На телефоне стоит сверить, что трещина растёт от удара, остаётся на месте при появлении карточки и что блик виден во время прокрутки преимуществ. Темп Standard, первый блик SUPER PRO и блики ELITE — отдельные пункты проверки.
- **Магазин и локации на `staging`.** `393870e` обновил подсказки первого сообщения и обратную связь в магазине. `c35a9a1` добавил покупку билетов из карточек направлений, изображения пиццы и попкорна и блокировку отдельных угощений по месту. Перепроверь на сборке чистоту карточек подарков и угощений, списание баксов при покупке, цену в Stars с приглушённой рублёвой ценой рядом и фирменные иконки. Заглушку выбора способа оплаты улучшения подписки проверь с действующим тарифом.
- **Итоги года на `staging`.** `c35a9a1` добавил вертикальные главы и сбор подробностей по посещениям и подаркам. На старых профилях проверь пустые состояния и появление данных после новых действий. Внешний вид входа в итоги и плавность переходов требуют оценки на телефоне.
- **Тестеры на `staging`.** В коде есть роль тестера, просмотр доступных действий и панель команды. Разрешения зависят от роли, например `test_grants` есть у разработчика, а staging блокирует реальные списания. Проверь путь с момента выдачи роли, видимость панели и доступ именно к предпросмотру покупок под тестовым аккаунтом.
- **Уведомления в основном боте.** `e97dc66` на `main` добавил уведомление разработчикам при запуске новой сборки. На `staging` есть свой механизм уведомлений. Перед переносом или публикацией проверь обе ветки и получателей.

## Где остановились с оплатой

- В Telegram работает путь **Stars**. `available_payment_methods()` возвращает Stars для Telegram-поверхностей, а изолированный staging блокирует реальные платежи. Старый маршрут `/api/shop/energizer/platega` по-прежнему зарегистрирован, но эта проверка отключает создание Platega-счёта через него. Внешний переход из Mini App не добавлялся. [Правила Telegram для цифровых товаров](https://core.telegram.org/bots/payments-stars#faq)
- Отдельная веб-витрина **уже есть в коде**. `GET /pay` показывает каталог, [website_pay.js](assets/website_pay.js) обслуживает форму, а `POST /api/pay` после Telegram Login создаёт счёт СБП или картой. Сервер выбирает цену по товару и сохраняет незавершённый заказ. `/api/platega/callback` и фоновая сверка передают подтверждение в `settle_website_payment`, которая сверяет заказ, сумму, валюту и получателя. Возврат на `/pay?returned=1` сам по себе средств не начисляет. Отдельная реальная оплата криптовалютой не подключена.
- Владелец сообщил, что получил Merchant ID и API-ключ. Рабочие настройки BotHost, регистрация callback и успешный реальный платёж не подтверждены. Следующий шаг при отдельной задаче по оплате — сверить существующую витрину с согласованным сценарием и прогнать её на фикстуре платёжного провайдера. Карточка по прямой ссылке на конкретный товар обсуждалась, её реализация не подтверждена.
- Схема переменных в [payments.env.example](deploy/payments.env.example) и руководство в [PAYMENTS.md](deploy/PAYMENTS.md). Нужны `PLATEGA_MERCHANT_ID`, `PLATEGA_SECRET`, `PLATEGA_SITE_URL`, `TELEGRAM_LOGIN_CLIENT_ID` и проверка `PLATEGA_REVIEW_MODE`. Для кабинета Platega проверь whitelist с фактическим исходящим IP хоста, если он требуется для магазина, и публичный HTTPS callback `/api/platega/callback`. Для веб-счёта сервер задаёт возврат на `/pay?returned=1`. Ключи и пользовательские данные хранятся вне Git, платёжные настройки не менялись при подготовке карты.

## Запуск и проверка

Локальные зависимости и быстрые проверки из корня репозитория:

```sh
python -m pip install -r requirements.txt
python -m py_compile app.py
python -m unittest discover -s tests
```

Точечный сценарий оплаты сайта: `python tests/check_website_payment_runtime.py`. Он использует тестовые ключи, временные данные и имитацию Platega. Для интерфейса используй `python tests/serve_repair_audit.py` и фикстуру `/app` на порту 8901. В другом терминале после установки Playwright и Chromium запускаются `python tests/check_atmosphere_browser.py` и `python tests/check_purchase_reveals.py`. Эти браузерные скрипты рассчитаны на Chromium по пути `/usr/bin/chromium`.

На хостинге основная точка входа — `python app.py`. Для отдельной тестовой службы используй [staging.env.example](deploy/staging.env.example) и [инструкцию staging](deploy/STAGING.md). Ключевые параметры — `RD_DEPLOYMENT=staging-web`, собственные `STAGING_WEBAPP_URL` и `STAGING_DATA_DIR`, `STAGING_AI=mock` для интерфейсных проверок. Этот режим обслуживает HTTP, Telegram polling выполняется отдельно. Production использует [production.env.example](deploy/production.env.example), свой `DATA_DIR` и постоянный том. Бот может открыть тестовую сборку через `/testapp`, если `RD_TEST_MINIAPP_URL` настроен на основном сервисе.

Публикация через [promote-staging.yml](.github/workflows/promote-staging.yml) проверяет, что сборка совпадает с вершиной `staging`, два файла правил совпадают с `main`, а GitHub может продвинуть `main` обновлением fast-forward. При расхождении веток согласуй отдельную задачу по переносу изменений. Инструкция владельца находится в [deploy/OWNER_GUIDE.md](deploy/OWNER_GUIDE.md).
