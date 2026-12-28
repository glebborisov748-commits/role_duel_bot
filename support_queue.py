"""Persistent support queue, FIFO within priority; old tickets cannot starve."""
import time


def tickets(settings):
    return settings.setdefault('support_tickets_v1', {})


def active(settings):
    now = time.time()
    def order(ticket):
        aged = now - ticket['created_at'] >= 86400
        priority = 0 if ticket.get('elite_payment') or aged else 1 if ticket['priority'] else 2
        return ticket['status'] != 'in_progress', priority, ticket['created_at'], int(ticket['id'])
    return sorted((t for t in tickets(settings).values() if t['status'] != 'resolved'), key=order)


def for_user(settings, uid):
    return sorted((t for t in tickets(settings).values() if t['user_id'] == int(uid)),
                  key=lambda t: (t['status'] == 'resolved', -int(t['id'])))


def for_order(settings, uid, order_id):
    return next((t for t in for_user(settings, uid) if t.get('order_id') == order_id), None)


def conversation(ticket):
    return ticket.get('conversation', [{'by': 'user', 'text': text} for text in ticket['messages']])


def add_message(ticket, text, by='user'):
    text = text[:3000]
    ticket['conversation'] = (conversation(ticket) + [{'by': by, 'text': text, 'at': time.time()}])[-40:]
    if by == 'user':
        ticket['messages'] = (ticket['messages'] + [text])[-20:]


def submit(settings, uid, text, priority=False, *, order_id=None, elite_payment=False, topic=None):
    queue = tickets(settings)
    if order_id:
        existing = for_order(settings, uid, order_id)
        if existing:
            return existing
    ticket = None if order_id else next((t for t in queue.values() if t['user_id'] == int(uid)
                                          and not t.get('order_id') and (t.get('topic') or 'general') == (topic or 'general')
                                          and t['status'] != 'resolved'), None)
    if ticket is None:
        ident = str(int(settings.get('support_ticket_sequence', 0)) + 1)
        settings['support_ticket_sequence'] = int(ident)
        ticket = dict(id=ident, user_id=int(uid), created_at=time.time(), status='waiting', priority=bool(priority), messages=[])
        if topic:
            ticket['topic'] = topic
        if order_id:
            ticket.update(order_id=order_id, elite_payment=bool(elite_payment))
        queue[ident] = ticket
    add_message(ticket, text)
    ticket['priority'] = bool(priority or ticket.get('elite_payment'))
    return ticket


def refresh_priorities(settings, lookup, lookup_order=None):
    """Refresh priorities from current subscriptions and verified payment orders."""
    changed = False
    for ticket in tickets(settings).values():
        if ticket['status'] == 'resolved':
            continue
        if lookup_order and ticket.get('order_id'):
            paid = lookup_order(ticket['user_id'], ticket['order_id'])
            if paid is not None and bool(ticket.get('elite_payment')) != paid:
                ticket['elite_payment'] = paid
                changed = True
        current = lookup(ticket['user_id'])
        if current is not None:
            priority = bool(current or ticket.get('elite_payment'))
            if ticket['priority'] != priority:
                ticket['priority'] = priority
                changed = True
    return changed


def snapshot(settings, uid):
    for i, ticket in enumerate(active(settings)):
        if ticket['user_id'] == int(uid):
            return dict(id=ticket['id'], position=i+1, status=ticket['status'], priority=ticket['priority'])
    return None


def claim(settings, ident, admin):
    ticket = tickets(settings).get(str(ident))
    if not ticket or ticket['status'] == 'resolved':
        return False
    if ticket['status'] == 'in_progress':
        return ticket.get('admin') == int(admin)
    waiting = [t for t in active(settings) if t['status'] == 'waiting']
    if not waiting or waiting[0]['id'] != ticket['id']:
        return False
    ticket.update(status='in_progress', admin=int(admin))
    return True


def resolve(settings, ident, admin, reply=None):
    ticket = tickets(settings).get(str(ident))
    if ticket and ticket['status'] == 'in_progress' and ticket.get('admin') == int(admin):
        if reply:
            add_message(ticket, reply, by='support')
        ticket.update(status='resolved', resolved_at=time.time())
        # Retain a bounded audit trail, never evict an active ticket.
        closed = sorted((t for t in tickets(settings).values() if t['status']=='resolved'), key=lambda t:t['resolved_at'])
        for old in closed[:-500]:
            del tickets(settings)[old['id']]
        return True
    return False


def reopen(settings, ident, uid, priority=False):
    """A resolved request can rejoin once; only its owner may reopen it."""
    old = tickets(settings).get(str(ident))
    if not old or old['user_id'] != int(uid) or old['status'] != 'resolved':
        return None
    if old.get('reopened_as'):
        return None
    if old.get('order_id'):
        if old.get('order_reopened'):
            return None
        old['order_reopened'] = True
        old.pop('admin', None)
        old.pop('resolved_at', None)
        old.update(status='waiting', created_at=time.time(), priority=bool(priority or old.get('elite_payment')))
        add_message(old, 'Проблема не решена')
        return old
    text = 'Проблема не решена · обращение #' + str(ident) + '\n\n' + '\n\n'.join(old['messages'])[-2400:]
    ticket = submit(settings, uid, text, priority)
    old['reopened_as'] = ticket['id']
    return ticket
