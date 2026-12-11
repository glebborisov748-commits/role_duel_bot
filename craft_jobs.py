"""Durable, stake-free work orders. The server owns recipes, revisions and payouts."""
import secrets
import time

JOBS = {
    'courier': dict(name='Кофейня', reward=120, items=('beans', 'milk', 'foam', 'ice', 'syrup'),
                    recipes=(('beans', 'milk', 'foam', 'serve'), ('beans', 'ice', 'milk', 'serve'), ('beans', 'syrup', 'milk', 'serve'))),
    'mine': dict(name='Конвейер', reward=130, items=('frame', 'board', 'switch', 'bulb', 'lens'),
                 recipes=(('frame', 'switch', 'bulb'), ('frame', 'board', 'lens'), ('board', 'bulb', 'lens'))),
    'dig': dict(name='Почта', reward=110,
                items=('box_s', 'box_m', 'box_l', 'tape_blue', 'tape_pink', 'tape_gold', 'tag_90', 'tag_130', 'tag_180'),
                recipes=(('box_s', 'tape_blue', 'tag_90'), ('box_m', 'tape_pink', 'tag_130'), ('box_l', 'tape_gold', 'tag_180'))),
}
MIN_SECONDS = 8
REST_SECONDS = 20


class JobError(ValueError):
    pass


def snapshot(user, job, now=None):
    now = time.time() if now is None else now
    spec = JOBS[job]
    run = user.get('craft_orders', {}).get(job)
    result = dict(name=spec['name'], reward=spec['reward'], items=list(spec['items']), run=None,
                  ready_in=max(0, int(user.get('craft_rest', {}).get(job, 0) - now + .999)))
    if run:
        result['run'] = {k: run[k] for k in ('id', 'revision', 'status', 'orders', 'cursor')}
        result['run']['claim_in'] = max(0, round(run['started'] + MIN_SECONDS - now, 2))
        # Older orders can still be finished with their original parts.
        result['items'] = list(dict.fromkeys([*result['items'], *(item for order in run['orders'] for item in order)]))
        result['run']['legacy'] = job == 'dig' and run['orders'][0][0] in ('a', 'b', 'c')
        result['run']['total'] = sum(len(order) for order in run['orders'])
    return result


def action(user, job, body, now=None, rng=None):
    now = time.time() if now is None else now
    rng = secrets.SystemRandom() if rng is None else rng
    if job not in JOBS or not isinstance(body, dict):
        raise JobError('Неизвестный заказ')
    runs = user.setdefault('craft_orders', {})
    rest = user.setdefault('craft_rest', {})
    run = runs.get(job)
    kind = body.get('action')
    if kind == 'start':
        if run and run['status'] in ('active', 'ready'):
            return 0
        if rest.get(job, 0) > now:
            raise JobError('Следующий заказ скоро появится')
        runs[job] = dict(id=secrets.token_hex(12), revision=0, status='active', cursor=0,
                         orders=[list(rng.choice(JOBS[job]['recipes'])) for _ in range(3)], started=now, last=0)
        return 0
    if not run or body.get('id') != run['id']:
        raise JobError('Заказ изменился. Обнови экран')
    # Repeating a successful claim can never pay again, even after a lost response.
    if kind == 'claim' and run['status'] == 'paid':
        return 0
    if type(body.get('revision')) is not int or body['revision'] != run['revision']:
        raise JobError('Этот шаг уже изменился. Попробуй ещё раз')
    if kind == 'claim':
        if run['status'] != 'ready':
            raise JobError('Сначала выполни все три заказа')
        if now < run['started'] + MIN_SECONDS:
            raise JobError('Заказ готовится. Осталось несколько секунд')
        run.update(status='paid', revision=run['revision'] + 1)
        rest[job] = now + REST_SECONDS
        return JOBS[job]['reward']
    if kind != 'place' or run['status'] != 'active':
        raise JobError('Этот шаг недоступен')
    if now - run['last'] < .15:
        raise JobError('Дождись завершения предыдущего движения')
    recipe = [item for order in run['orders'] for item in order]
    token = body.get('item')
    if not isinstance(token, str) or token != recipe[run['cursor']]:
        raise JobError('Сверься с заказом. Можно попробовать ещё раз')
    run.update(cursor=run['cursor'] + 1, revision=run['revision'] + 1, last=now)
    if run['cursor'] == len(recipe):
        run['status'] = 'ready'
    return 0
