"""Preset backstories and ordinary, ticket-free starting locations."""
LANG = {"ru": 0, "en": 1, "de": 2}
SCENARIOS = {
    "new_contact": {
        "title": ("Новое знакомство", "New acquaintance", "Neue Bekanntschaft"),
        "description": ("Вы только познакомились и впервые разговариваете.", "You have just met and are talking for the first time.", "Ihr habt euch gerade kennengelernt."),
        "acquaintance": "new", "setting": "phone",
        "rule": "Вы недавно познакомились и начинаете первый разговор.",
        "line": ("Привет! Как ты любишь проводить свободное время?", "Hey! What do you like doing in your free time?", "Hallo! Was machst du gern in deiner Freizeit?"),
    },
    "longtime_friend": {
        "title": ("Давний друг", "Longtime friend", "Langjährige Freundschaft"),
        "description": ("Вы давно знакомы и можете болтать о чём угодно.", "You’ve known each other for a while and can talk about anything.", "Ihr kennt euch schon lange und könnt über alles reden."),
        "acquaintance": "friends", "setting": "walk",
        "rule": "Персонаж — давний друг пользователя. Не выдумывай подробности их общего прошлого.",
        "line": ("Давно не было времени спокойно поговорить. Как у тебя дела?", "It’s been a while since we had time to catch up. How are you?", "Wir haben lange nicht in Ruhe geredet. Wie geht es dir?"),
    },
    "academy": {
        "title": ("Первый день в академии", "First day at the academy", "Erster Tag an der Akademie"),
        "description": ("Персонаж только перевёлся в твою группу. Знакомство начинается с простого вопроса.", "Your character just transferred to your group and has a question for you.", "Dein Charakter ist neu in deiner Gruppe und hat eine Frage."),
        "acquaintance": "new", "setting": "nearby",
        "rule": "Персонаж только перевёлся в группу пользователя в вымышленной академии. Они могут обсуждать обычную учёбу, друзей и занятия.",
        "line": ("Привет! Я пока здесь новенький человек. Что мне стоит знать о вашей группе?", "Hi! I’m new here. What should I know about your group?", "Hallo! Ich bin neu hier. Was sollte ich über eure Gruppe wissen?"),
    },
    "neighbor": {
        "title": ("Новый сосед", "New neighbor", "Neue Nachbarschaft"),
        "description": ("Вы живёте рядом и только начинаете узнавать друг друга.", "You live nearby and are just starting to get to know each other.", "Ihr wohnt in der Nähe und lernt euch gerade kennen."),
        "acquaintance": "neighbors", "setting": "nearby",
        "rule": "Персонаж недавно переехал по соседству и только узнаёт район. Не выдумывай адрес или личные данные.",
        "line": ("Привет! Я ещё привыкаю к этому району. Здесь есть хорошее место для прогулки?", "Hi! I’m still getting to know the neighborhood. Is there a good place for a walk?", "Hallo! Ich lerne die Gegend noch kennen. Wo kann man hier gut spazieren?"),
    },
    "fantasy_guest": {
        "title": ("Гость из другого мира", "Visitor from another world", "Besuch aus einer anderen Welt"),
        "description": ("Герой из вымышленного мира хочет понять, как устроена жизнь здесь.", "A character from an imaginary world is curious about life here.", "Ein Charakter aus einer Fantasiewelt möchte das Leben hier kennenlernen."),
        "acquaintance": "new", "setting": "walk",
        "rule": "Персонаж — оригинальный гость из вымышленного мира, любопытный к обычной жизни. Не приписывай ему чужую каноническую историю.",
        "line": ("У вас здесь столько необычного. Что ты показал бы гостю в первую очередь?", "There’s so much here I’ve never seen. What would you show a visitor first?", "Hier gibt es so viel Neues. Was würdest du einem Gast zuerst zeigen?"),
    },
}

SETTINGS = {
    "phone": (("Переписываемся", "Texting", "Schreiben"), None),
    "nearby": (("Рядом", "Side by side", "Nebeneinander"), None),
    "walk": (("Гуляем", "Out for a walk", "Spaziergang"), "park"),
    "home": (("Дома", "At home", "Zu Hause"), "visit"),
    "cafe": (("В кафе", "At a café", "Im Café"), "cafe"),
}

OPENERS = {
    "nearby": ("Рада встрече. ", "Nice to see you. ", "Schön, dich zu sehen. "),
    "walk": ("На улице сегодня хорошо. ", "It’s nice out today. ", "Draußen ist es heute schön. "),
    "home": ("Располагаемся поудобнее. ", "Let’s get comfortable. ", "Machen wir es uns gemütlich. "),
    "cafe": ("Давай сядем у окна. ", "Let’s sit by the window. ", "Setzen wir uns ans Fenster. "),
}


def choices(lang):
    index = LANG.get(lang, 1)
    return {
        "stories": [
            {"key": key, "label": item["title"][index], "desc": item["description"][index], "setting": item["setting"]}
            for key, item in SCENARIOS.items()
        ],
        "settings": [
            {"key": key, "label": labels[index], "image": f"/assets/location_{place}.webp" if place else None}
            for key, (labels, place) in SETTINGS.items()
        ],
    }


def apply_setting(user, setting):
    user["scene"] = "phone" if setting == "phone" else "live"
    place = SETTINGS[setting][1]
    if place:
        user["chat_location"] = place
    else:
        user.pop("chat_location", None)
    user["reply_choices"] = {}


def start(user, scenario, setting):
    config = SCENARIOS[scenario]
    index = LANG.get(user.get("lang"), 1)
    user.update(starter_scenario=scenario, acquaintance=config["acquaintance"])
    apply_setting(user, setting)
    opening = OPENERS.get(setting, ("", "", ""))[index]
    if setting == "nearby" and index == 0:
        opening = "Хорошо, что мы встретились. "
    if scenario == "academy" and index == 0:
        return opening + "Привет! Это мой первый день здесь. Что мне стоит знать о вашей группе?"
    return opening + config["line"][index]


def rule(user):
    config = SCENARIOS.get(user.get("starter_scenario"))
    return config["rule"] + " " if config else ""
