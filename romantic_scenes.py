"""Reviewed, non-explicit romantic episodes shared by the app and Telegram.

No chat history, old scene prose, custom character instructions or model output is
used to compose these episodes. Compatibility keys and existing credits stay intact.
"""
import secrets

VERSION = 1
PARTS = 3


def labels(ru, en, de):
    return dict(emoji='', ru=ru, en=en, de=de)


SCENES = {
    'date': labels('Уютное свидание', 'A cosy date', 'Ein gemütliches Date'),
    'walk': labels('Прогулка вдвоём', 'A walk together', 'Ein Spaziergang zu zweit'),
    'movie': labels('Вечер кино', 'Movie night', 'Filmabend'),
    'surprise': labels('Маленький сюрприз', 'A little surprise', 'Eine kleine Überraschung'),
    'morning': labels('Доброе утро', 'A good morning', 'Ein guter Morgen'),
    'kiss': labels('Нежный поцелуй', 'A gentle kiss', 'Ein zärtlicher Kuss'),
    'random': labels('Выбрать за меня', 'Surprise me', 'Überrasch mich'),
}
LOCATIONS = {
    'any': labels('Подходящее место', 'A suitable place', 'Ein passender Ort'),
    'cafe': labels('В кафе', 'At a café', 'Im Café'),
    'park': labels('В парке', 'In the park', 'Im Park'),
    'home': labels('Дома', 'At home', 'Zu Hause'),
    'beach': labels('У моря', 'By the sea', 'Am Meer'),
    'museum': labels('В музее', 'At a museum', 'Im Museum'),
}
SCENE_LOCATIONS = {
    'date': {'cafe', 'home'}, 'walk': {'park', 'beach'},
    'movie': {'home'}, 'morning': {'home', 'cafe'},
    'kiss': {'home', 'park', 'beach'},
}
INITIATORS = {
    'any': labels('По настроению', 'Follow the moment', 'Nach Stimmung'),
    'character': labels('Персонаж предлагает', 'Your companion suggests', 'Der Charakter schlägt etwas vor'),
    'user': labels('Твоя идея', 'Your idea', 'Deine Idee'),
}

# Each part is a complete action-and-dialogue beat, without escalating content.
EVENTS = {
    'ru': {
        'date': (
            '*На столе появляются две чашки. Я устраиваюсь напротив и улыбаюсь.*\n\nРасскажешь про маленькую радость этой недели? Мне хочется узнать именно твою.',
            '*На салфетке появляется смешной набросок нашего будущего путешествия.*\n\nВот здесь обязательно будет остановка ради самого вкусного какао. А что добавишь ты?',
            '*Я складываю салфетку с рисунком и бережно убираю её.*\n\nСохраним наш план? Не обязательно далеко ехать, чтобы день оказался особенным.',
        ),
        'walk': (
            '*Я останавливаюсь у развилки и показываю на тихую дорожку.*\n\nМожно никуда не спешить. Пойдём туда или выберем твой маршрут?',
            '*Мы замечаем забавное облако. Я пытаюсь разглядеть в нём корабль и смеюсь.*\n\nПо-моему, это всё-таки очень важный кот. А ты что видишь?',
            '*У конца дорожки я ненадолго останавливаюсь, запоминая этот вид.*\n\nМне понравилось гулять с тобой. В следующий раз можно принести термос и выбрать новую дорогу.',
        ),
        'movie': (
            '*На столике стоят попкорн и два стакана. Я оставляю рядом свободное место.*\n\nПриключение или комедию? Выбирай, а я обещаю не рассказывать концовку.',
            '*В смешной сцене я не удерживаюсь от смеха и ненадолго ставлю фильм на паузу.*\n\nПодожди, мы бы с таким планом точно заблудились уже в самом начале!',
            '*На экране идут титры. Я выключаю яркий свет телевизора.*\n\nКакой момент тебе запомнился? Мне нравится, что теперь у нас есть фильм, который можно вспомнить вместе.',
        ),
        'surprise': (
            '*Я достаю небольшую открытку с нарисованной звездой.*\n\nЭто тебе. Без повода — просто захотелось сделать твой день чуть теплее.',
            '*На обратной стороне открытки — три маленьких квадратика для будущих планов.*\n\nДавай запишем по одной идее. Третье место оставим для чего-нибудь неожиданного.',
            '*Я показываю на последнюю пустую строчку и улыбаюсь.*\n\nПусть она пока останется свободной. Иногда лучшие планы появляются сами.',
        ),
        'morning': (
            '*Я приоткрываю штору. Мягкий дневной свет ложится на стол.*\n\nДоброе утро. Давай начнём день спокойно — чай или какао?',
            '*Рядом с чашками появляется листок с коротким списком приятных дел.*\n\nОдно важное дело и одна маленькая радость. Какой будет твоя?',
            '*Я убираю список под чашку, чтобы он не потерялся.*\n\nПусть сегодня найдётся время и для отдыха. Потом расскажешь, что получилось?',
        ),
        'kiss': (
            '*Я встречаю твой взгляд и тепло улыбаюсь, оставляя тебе пространство.*\n\nМне хорошо рядом с тобой. Можно тебя поцеловать? Если не хочется, просто побудем вместе.',
            '*Я чуть склоняю голову и улыбаюсь.*\n\nЕсли тебе тоже хочется, пусть это будет короткий нежный поцелуй. А если нет — я с радостью просто поговорю с тобой.',
            '*Я отступаю на полшага и тепло улыбаюсь.*\n\nМожет, немного прогуляемся? Мне хочется, чтобы тебе рядом было спокойно и уютно.',
        ),
    },
    'en': {
        'date': (
            '*Two cups arrive on the table. I settle into the opposite seat with a smile.*\n\nTell me about one small good thing from your week. I would love to hear yours.',
            '*I draw a funny little map of a future trip on a napkin.*\n\nThis stop is definitely for hot chocolate. What would you add?',
            '*I carefully fold the napkin with our map.*\n\nShall we keep our plan? A day can be special without travelling far.',
        ),
        'walk': (
            '*I stop at a fork and point towards a quiet path.*\n\nThere is no rush. Shall we go this way, or follow your route?',
            '*I notice a funny cloud and try to find a ship in its shape.*\n\nActually, that might be a very important cat. What do you see?',
            '*At the end of the path, I pause to remember the view.*\n\nI liked walking with you. Next time we could bring a flask and try another route.',
        ),
        'movie': (
            '*Popcorn and two drinks wait on the table. I leave a space beside me.*\n\nAdventure or comedy? You choose. I promise no spoilers.',
            '*A funny scene makes me laugh, and I pause the film for a moment.*\n\nWith that plan, we would have been lost before the adventure even started!',
            '*The credits roll. I turn off the bright television screen.*\n\nWhich moment stayed with you? I like having a film we can remember together.',
        ),
        'surprise': (
            '*I take out a small postcard with a hand-drawn star.*\n\nThis is for you. No special reason — I just wanted to brighten your day.',
            '*There are three tiny boxes for future plans on the back of the card.*\n\nOne idea each? We can leave the third box for a surprise.',
            '*I point at the last empty line and smile.*\n\nLet us leave it open for now. Sometimes the best plans happen on their own.',
        ),
        'morning': (
            '*I open the curtain a little. Soft daylight reaches the table.*\n\nGood morning. Let us start slowly — tea or hot chocolate?',
            '*I put a short list of nice things to do beside the cups.*\n\nOne useful thing and one small joy. What would yours be?',
            '*I slide the list under a cup so it will not get lost.*\n\nI hope there is room for a rest today too. Tell me how it goes later?',
        ),
        'kiss': (
            '*I meet your eyes with a warm smile, giving you space.*\n\nI like being here with you. May I kiss you? We can simply spend time together if you prefer.',
            '*I tilt my head a little and smile.*\n\nIf you would like it too, it can be a brief, gentle kiss. Otherwise, I am happy just to talk.',
            '*I take half a step back with a warm smile.*\n\nShall we take a little walk? I want you to feel comfortable here with me.',
        ),
    },
    'de': {
        'date': (
            '*Zwei Tassen stehen auf dem Tisch. Ich setze mich lächelnd gegenüber.*\n\nErzähl mir von einer kleinen Freude dieser Woche. Ich würde sie gerne kennenlernen.',
            '*Auf einer Serviette zeichne ich eine lustige Karte für einen Ausflug.*\n\nHier halten wir auf jeden Fall für Kakao. Was würdest du hinzufügen?',
            '*Ich falte die Serviette mit unserer Karte sorgfältig zusammen.*\n\nHeben wir den Plan auf? Ein besonderer Tag braucht keine weite Reise.',
        ),
        'walk': (
            '*An einer Weggabelung zeige ich auf einen ruhigen Pfad.*\n\nWir haben Zeit. Gehen wir hier entlang oder nehmen wir deinen Weg?',
            '*Ich entdecke eine lustige Wolke und suche darin ein Schiff.*\n\nVielleicht ist das doch eine sehr wichtige Katze. Was siehst du?',
            '*Am Ende des Weges halte ich kurz inne und merke mir den Ausblick.*\n\nDer Spaziergang mit dir war schön. Nächstes Mal könnten wir eine Thermoskanne mitbringen.',
        ),
        'movie': (
            '*Popcorn und zwei Getränke stehen bereit. Neben mir bleibt ein Platz frei.*\n\nAbenteuer oder Komödie? Du darfst wählen. Ich verrate das Ende nicht.',
            '*Eine lustige Szene bringt mich zum Lachen. Ich pausiere den Film kurz.*\n\nMit diesem Plan hätten wir uns schon vor dem Abenteuer verlaufen!',
            '*Der Abspann läuft. Ich schalte den hellen Bildschirm aus.*\n\nWelcher Moment bleibt dir in Erinnerung? Jetzt haben wir einen Film, an den wir gemeinsam denken können.',
        ),
        'surprise': (
            '*Ich hole eine kleine Karte mit einem gezeichneten Stern hervor.*\n\nDie ist für dich. Einfach so — ich wollte deinen Tag etwas schöner machen.',
            '*Auf der Rückseite sind drei kleine Felder für künftige Pläne.*\n\nJeder eine Idee? Das dritte Feld lassen wir für eine Überraschung frei.',
            '*Lächelnd zeige ich auf die letzte leere Zeile.*\n\nLassen wir sie noch offen. Manchmal entstehen die besten Pläne ganz von selbst.',
        ),
        'morning': (
            '*Ich öffne den Vorhang ein wenig. Weiches Tageslicht fällt auf den Tisch.*\n\nGuten Morgen. Fangen wir ruhig an — Tee oder Kakao?',
            '*Neben den Tassen liegt eine kurze Liste schöner Vorhaben.*\n\nEine wichtige Sache und eine kleine Freude. Was wäre deine?',
            '*Ich schiebe die Liste unter eine Tasse, damit sie nicht verloren geht.*\n\nHoffentlich bleibt heute auch Zeit für eine Pause. Erzählst du mir später, wie es lief?',
        ),
        'kiss': (
            '*Ich sehe dich mit einem warmen Lächeln an und lasse dir Raum.*\n\nIch bin gerne mit dir hier. Darf ich dich küssen? Wir können auch einfach Zeit zusammen verbringen.',
            '*Ich neige leicht den Kopf und lächle.*\n\nWenn du auch möchtest, kann es ein kurzer, zärtlicher Kuss sein. Sonst unterhalte ich mich genauso gerne mit dir.',
            '*Ich trete einen halben Schritt zurück und lächle warm.*\n\nMachen wir einen kleinen Spaziergang? Ich möchte, dass du dich bei mir wohlfühlst.',
        ),
    },
}
ATMOSPHERE = {
    'ru': {'cafe': 'За окном оживлённая улица, а в кафе тихо звенят чашки.', 'park': 'В парке шуршат листья и слышны далёкие голоса.', 'home': 'Дома уютно, и привычная суета остаётся за дверью.', 'beach': 'Волны мягко касаются берега, в воздухе пахнет морем.', 'museum': 'В музейном зале тихо, свет ложится на картины.'},
    'en': {'cafe': 'The street outside is busy; inside the café, cups clink softly.', 'park': 'Leaves rustle in the park, with distant voices along the paths.', 'home': 'Home feels cosy, with the usual bustle left outside.', 'beach': 'Waves gently reach the shore; the air smells of the sea.', 'museum': 'The gallery is quiet, with soft light falling on the paintings.'},
    'de': {'cafe': 'Draußen ist die Straße belebt, im Café klirren leise die Tassen.', 'park': 'Im Park rascheln Blätter, von den Wegen sind ferne Stimmen zu hören.', 'home': 'Zu Hause ist es gemütlich, die Hektik bleibt vor der Tür.', 'beach': 'Wellen erreichen sanft das Ufer, die Luft riecht nach Meer.', 'museum': 'Der Museumssaal ist still, weiches Licht fällt auf die Bilder.'},
}
OPENINGS = {
    'ru': ('Хочется задержаться в этом моменте ещё немного.', 'В этой небольшой паузе есть что-то очень тёплое.', 'Здесь легко отвлечься от суеты и просто побыть рядом.'),
    'en': ('It feels good to stay in this moment a little longer.', 'There is something warm about this little pause.', 'It is easy to leave the bustle behind and simply spend time together.'),
    'de': ('Es ist schön, in diesem Moment noch etwas zu verweilen.', 'Diese kleine Pause hat etwas Warmes.', 'Hier lässt sich die Hektik vergessen und Zeit miteinander verbringen.'),
}
INVITATIONS = {
    'ru': {'any': 'Как тебе такая идея?', 'character': 'Можно предложить тебе кое-что приятное?', 'user': 'А чего бы хотелось тебе? Мне интересно услышать твою идею.'},
    'en': {'any': 'How does that sound?', 'character': 'May I suggest something nice?', 'user': 'What would you like? I would love to hear your idea.'},
    'de': {'any': 'Wie klingt das für dich?', 'character': 'Darf ich etwas Schönes vorschlagen?', 'user': 'Was würdest du gerne tun? Deine Idee interessiert mich.'},
}


def locations(scene_type):
    if scene_type not in SCENES:
        return []
    allowed = SCENE_LOCATIONS.get(scene_type)
    return [key for key in LOCATIONS if key == 'any' or allowed is None or key in allowed]


def _text(scene):
    lang = scene['lang']
    return ('*' + ATMOSPHERE[lang][scene['location']] + ' ' + OPENINGS[lang][scene['variant']] + '*\n\n'
            + INVITATIONS[lang][scene['dominant']] + '\n\n'
            + EVENTS[lang][scene['scene_type']][scene['parts'] - 1])


def is_current(scene):
    """Only our exact reviewed text can appear or continue; legacy prose stays private."""
    if not isinstance(scene, dict) or type(scene.get('romance_version')) is not int or scene['romance_version'] != VERSION:
        return False
    try:
        return (scene['scene_type'] in EVENTS['ru'] and scene['location'] != 'any'
                and scene['location'] in locations(scene['scene_type'])
                and scene['dominant'] in INITIATORS and scene['lang'] in EVENTS
                and type(scene['parts']) is int and 1 <= scene['parts'] <= PARTS
                and type(scene['variant']) is int and 0 <= scene['variant'] < 3
                and scene['text'] == _text(scene))
    except (KeyError, TypeError, IndexError):
        return False


def can_continue(scene):
    return is_current(scene) and scene['parts'] < PARTS


def create(user, scene_type, location='any', dominant='any', continuing=False, rng=None):
    rng = secrets.SystemRandom() if rng is None else rng
    if continuing:
        previous = user.get('last_hot_scene')
        if not can_continue(previous):
            raise ValueError('Выбери новую романтическую сцену.')
        scene = {key: previous[key] for key in ('scene_type', 'location', 'dominant', 'lang', 'variant', 'romance_version')}
        scene['parts'] = previous['parts'] + 1
    else:
        if not all(isinstance(value, str) for value in (scene_type, location, dominant)) or scene_type not in SCENES or location not in locations(scene_type) or dominant not in INITIATORS:
            raise ValueError('Выбери доступный сюжет и подходящее место.')
        if scene_type == 'random':
            scene_type = rng.choice([key for key in EVENTS['ru'] if location in locations(key)])
        if location == 'any':
            location = rng.choice([key for key in locations(scene_type) if key != 'any'])
        scene = dict(scene_type=scene_type, location=location, dominant=dominant,
                     lang=user.get('lang') if user.get('lang') in EVENTS else 'en',
                     variant=rng.randrange(3), parts=1, romance_version=VERSION)
    scene['arc_position'] = 1  # retained only for old storage/API compatibility
    scene['text'] = _text(scene)
    return scene


APP_TEXTS = {
    'ru': dict(hot_title='Романтические сцены', hot_btn='Романтические сцены',
        hot_note='Истории о свиданиях, заботе и симпатии, без откровенных описаний. Три части в каждой истории; каждая использует 1 сцену из запаса.',
        hot_left='Доступно сцен: {n}', hot_type='Выбери историю', hot_place='Где встретимся?',
        hot_lead='Кто предложит идею?', hot_go='Начать историю', hot_continue='Следующая часть',
        hot_new='Новая история', hot_writing='Готовлю историю…', hot_buy='Ещё одна сцена · {price}⭐',
        hot_none='Сцены дают подписки, задания и награды. Можно также купить одну сцену.',
        hot_last='Наша история', hot_chip='Сцены'),
    'en': dict(hot_title='Romantic scenes', hot_btn='Romantic scenes',
        hot_note='Non-explicit stories about dates, care and affection. Three parts per story; each uses 1 scene credit.',
        hot_left='Scenes available: {n}', hot_type='Choose a story', hot_place='Where shall we meet?',
        hot_lead='Who suggests an idea?', hot_go='Start the story', hot_continue='Next part',
        hot_new='A new story', hot_writing='Preparing your story…', hot_buy='One more scene · {price}⭐',
        hot_none='Subscriptions, quests and rewards include scenes. You can also buy one.',
        hot_last='Our story', hot_chip='Scenes'),
    'de': dict(hot_title='Romantische Szenen', hot_btn='Romantische Szenen',
        hot_note='Geschichten über Treffen, Fürsorge und Zuneigung, ohne explizite Inhalte. Drei Teile je Geschichte; jeder nutzt 1 Szene aus deinem Vorrat.',
        hot_left='Verfügbare Szenen: {n}', hot_type='Wähle eine Geschichte', hot_place='Wo treffen wir uns?',
        hot_lead='Wer schlägt eine Idee vor?', hot_go='Geschichte beginnen', hot_continue='Nächster Teil',
        hot_new='Neue Geschichte', hot_writing='Geschichte wird vorbereitet…', hot_buy='Noch eine Szene · {price}⭐',
        hot_none='Abos, Aufgaben und Belohnungen enthalten Szenen. Du kannst auch eine kaufen.',
        hot_last='Unsere Geschichte', hot_chip='Szenen'),
}
BOT_TEXTS = {
    'ru': dict(hot_btn='Романтические сцены', intim_buy_btn='Купить романтическую сцену ({price}⭐)',
        intim_menu_title='**Романтические сцены**\n\nДоступно сцен: {n}\nВыбери историю. Без откровенных описаний.',
        intim_choose_location='Где встретимся?', intim_choose_dominant='Кто предложит идею?',
        intim_none='Сейчас нет доступных романтических сцен. Их дают подписки, задания и награды; можно также купить сцену.',
        intim_generating='Готовлю романтическую историю…', intim_free_level='Тебе доступна романтическая сцена за уровень общения!',
        intim_free_sub='Романтические сцены по подписке обновлены.', intim_left='Доступно сцен: {n}',
        intim_left_cta='Новая история — /hot', intim_scene_footer='История: {scene}\nМесто: {place}',
        intim_continue_btn='Следующая часть', intim_need_character='Сначала создай персонажа.',
        invoice_intim_title='Романтическая сцена', invoice_intim_desc='Одна часть романтической истории без откровенного контента.',
        invoice_intim_label='Романтическая сцена', payment_intim_success='Сцена добавлена. Открыть романтические истории: /hot',
        spin_win_intim='Романтические сцены: +{value}', intim_new_required='Выбери новую романтическую историю — /hot.'),
    'en': dict(hot_btn='Romantic scenes', intim_buy_btn='Buy a romantic scene ({price}⭐)',
        intim_menu_title='**Romantic scenes**\n\nScenes available: {n}\nChoose a non-explicit story.',
        intim_choose_location='Where shall we meet?', intim_choose_dominant='Who suggests an idea?',
        intim_none='No scenes available right now. Subscriptions, quests and rewards include scenes; you can also buy one.',
        intim_generating='Preparing your romantic story…', intim_free_level='A romantic scene unlocked for your conversation level!',
        intim_free_sub='Your subscription scenes have refreshed.', intim_left='Scenes available: {n}',
        intim_left_cta='New story: /hot', intim_scene_footer='Story: {scene}\nPlace: {place}',
        intim_continue_btn='Next part', intim_need_character='Create a character first.',
        invoice_intim_title='Romantic scene', invoice_intim_desc='One part of a non-explicit romantic story.',
        invoice_intim_label='Romantic scene', payment_intim_success='Scene added. Open romantic stories: /hot',
        spin_win_intim='Romantic scenes: +{value}', intim_new_required='Choose a new romantic story: /hot.'),
    'de': dict(hot_btn='Romantische Szenen', intim_buy_btn='Romantische Szene kaufen ({price}⭐)',
        intim_menu_title='**Romantische Szenen**\n\nVerfügbare Szenen: {n}\nWähle eine Geschichte ohne explizite Inhalte.',
        intim_choose_location='Wo treffen wir uns?', intim_choose_dominant='Wer schlägt eine Idee vor?',
        intim_none='Zurzeit sind keine Szenen verfügbar. Abos, Aufgaben und Belohnungen enthalten Szenen; du kannst auch eine kaufen.',
        intim_generating='Die romantische Geschichte wird vorbereitet…', intim_free_level='Eine romantische Szene für deine Gesprächsstufe freigeschaltet!',
        intim_free_sub='Deine Abo-Szenen wurden erneuert.', intim_left='Verfügbare Szenen: {n}',
        intim_left_cta='Neue Geschichte: /hot', intim_scene_footer='Geschichte: {scene}\nOrt: {place}',
        intim_continue_btn='Nächster Teil', intim_need_character='Erstelle zuerst einen Charakter.',
        invoice_intim_title='Romantische Szene', invoice_intim_desc='Ein Teil einer romantischen Geschichte ohne explizite Inhalte.',
        invoice_intim_label='Romantische Szene', payment_intim_success='Szene hinzugefügt. Romantische Geschichten öffnen: /hot',
        spin_win_intim='Romantische Szenen: +{value}', intim_new_required='Wähle eine neue romantische Geschichte: /hot.'),
}
