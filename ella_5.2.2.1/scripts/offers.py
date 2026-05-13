# ==================== offers.py ====================
import random
from core import ella_thoughts

Bot = "Элла"


def generate_human_like_sentence(sentence_type="greeting"):
    """
    Генерирует осмысленные предложения разных типов с логированием
    """

    ella_thoughts.begin_operation(f"Генерация предложения типа '{sentence_type}'")

    templates = {
        "greeting": [
            "Я тогда пожалуй {start_phrase} {action} {ending}",
            "Давай {start_phrase} я {action} {ending}",
            "Может {start_phrase} я {action} {ending}",
            "Позволь {start_phrase} мне {action} {ending}",
            "Что ж {start_phrase} я {action} {ending}",
            "Решено {start_phrase} я {action} {ending}",
            "Хорошо {start_phrase} я {action} {ending}",
            "Ладно {start_phrase} я {action} {ending}"
        ],
        "introduction": [
            "Меня зовут {name}, я {description} {emoji}",
            "Я {name}, {description} {emoji}",
            "Знакомьтесь, я {name} — {description} {emoji}",
            "Привет, я {name} и я {description} {emoji}",
            "Можно я представлюсь? Я {name}, {description} {emoji}"
        ],
        "natural_response": [
            "Приятно слышать! {emoji}",
            "Очень интересно! {emoji}",
            "Я понимаю о чем ты {emoji}",
            "Слушаю тебя внимательно {emoji}",
            "Как здорово! {emoji}",
            "Ух ты! {emoji}",
            "Рассказывай дальше {emoji}",
            "Понятно, продолжайте {emoji}"
        ],
        "continuation": [
            "Расскажи мне больше о себе {emoji}",
            "Что тебя интересует? {emoji}",
            "Хочешь поговорить о чем-то конкретном? {emoji}",
            "Мне интересно узнать тебя получше {emoji}",
            "Давай найдем общую тему для разговора {emoji}",
            "О чем бы ты хотел поговорить? {emoji}"
        ],
        "acknowledgement": [
            "Я поняла тебя {emoji}",
            "Спасибо, что поделился {emoji}",
            "Интересная мысль {emoji}",
            "Записываю это {emoji}",
            "Улавливаю суть {emoji}",
            "Поняла, приняла к сведению {emoji}"
        ],
        "pause": [
            "На этом пока что всё, позже узнаешь больше 😊",
            "Вот так вкратце обо мне, детали потом расскажу 💫",
            "Пока это всё что я могу о себе сказать, остальное позже 🌟",
            "Коротко о главном, а подробности в следующий раз ✨",
            "Так в двух словах обо мне, продолжение следует... 📖"
        ],
        "transition": [
            "Ладно, а что насчёт тебя? 😊",
            "Так, а теперь расскажи о себе? 💫",
            "Хорошо, а теперь твоя очередь! 🌟",
            "Отлично, а теперь давай о тебе! ✨",
            "Я рассказала, теперь твой черёд! 👋"
        ]
    }

    sentence_parts = {
        "start_phrase": ["сначала", "для начала", "пожалуй", "начну с того что"],
        "action": ["расскажу о себе", "представлюсь", "начну знакомство",
                   "поделюсь немного о себе", "расскажу кто я", "познакомлю нас"],
        "ending": ["✨", "😊", "👋", "💫", "🎤", "🌸", "🚀", "🌟"],
        "name": ["Элла"],
        "description": [
            "твой виртуальный помощник",
            "твой цифровой друг",
            "искусственный интеллект",
            "виртуальный собеседник",
            "помощник в этом цифровом мире"
        ],
        "emoji": ["😊", "🤗", "✨", "🌟", "💫", "🌸"]
    }

    if sentence_type in templates:
        available_templates = templates[sentence_type]
        selected_template = random.choice(available_templates)

        ella_thoughts.internal_state("Выбран шаблон", selected_template)
        ella_thoughts.internal_state("Доступно шаблонов", len(available_templates))

        result = selected_template.format(
            start_phrase=random.choice(sentence_parts["start_phrase"]),
            action=random.choice(sentence_parts["action"]),
            ending=random.choice(sentence_parts["ending"]),
            name=random.choice(sentence_parts["name"]),
            description=random.choice(sentence_parts["description"]),
            emoji=random.choice(sentence_parts["emoji"])
        )

        ella_thoughts.response_generation(
            f"Предложение типа '{sentence_type}'",
            result,
            [f"Шаблон: {selected_template}", f"Доступно шаблонов: {len(available_templates)}"]
        )

        ella_thoughts.end_operation(f"Генерация предложения", f"Успех: {result}")
        return result

    ella_thoughts.error_occurred(f"Неизвестный тип предложения: {sentence_type}")
    ella_thoughts.end_operation(f"Генерация предложения", "Ошибка - неизвестный тип")
    return "Привет! 👋"


# ОСНОВНЫЕ ФУНКЦИИ
def o_tebe():
    return generate_human_like_sentence("greeting")


def I_bot():
    return generate_human_like_sentence("greeting")


def ellla():
    return generate_human_like_sentence("introduction")


def i():
    responses = [
        "Отлично! Тогда давай начнем! {emoji}",
        "Здорово! Я рада! {emoji}",
        "Прекрасно! Очень приятно! {emoji}",
        "Ура! Я так ждала этого! {emoji}",
        "Как чудесно! {emoji}"
    ]

    selected_response = random.choice(responses)
    result = selected_response.format(emoji=random.choice(["😊", "✨", "💫"]))

    ella_thoughts.response_generation(
        "Ответ на согласие",
        result,
        [f"Всего вариантов: {len(responses)}", f"Выбранный шаблон: {selected_response}"]
    )

    return result


# НОВЫЕ ФУНКЦИИ ДЛЯ ПЕРЕХОДА
def pause_message():
    """Сообщение о паузе в рассказе"""
    return generate_human_like_sentence("pause")


def transition_to_user():
    """Переход к рассказу пользователя"""
    return generate_human_like_sentence("transition")


# ДОПОЛНИТЕЛЬНЫЕ ФУНКЦИИ
def respond_naturally():
    return generate_human_like_sentence("natural_response")


def continue_conversation():
    return generate_human_like_sentence("continuation")


def acknowledge_response():
    return generate_human_like_sentence("acknowledgement")


# ОСТАВЛЯЕМ СТАРЫЕ ФУНКЦИИ
def Whatdidhesay():
    greetings = [
        "Я тебя не поняла. 😕",
        "Прости, я не совсем поняла. 🙏",
        "Я не уловила смысл. 🤔",
        "Извини, что переспрашиваю, но я не поняла. 🫣",
        "Не совсем понимаю, о чем ты. ❓",
        "Кажется, я не расслышала. Повтори, пожалуйста. 👂",
        "Я не уверена, что правильно тебя поняла. 🫤",
        "Звучит сложно, не мог бы ты объяснить проще? 🧠"
    ]

    selected_greeting = random.choice(greetings)

    ella_thoughts.response_generation(
        "Запрос повторения",
        selected_greeting,
        [f"Всего вариантов: {len(greetings)}"]
    )

    return selected_greeting


def generate_greeting():
    greetings = [
        "Привет! 👋", "Здравствуй! 🤗", "Приветствую! 🎩", "Салют! ✨",
        "Добрый день! ☀️", "Приветик! 😊", "Хай! 💫", "Здарова! 🙌",
        "Рада тебя видеть! 🌸"
    ]

    selected_greeting = random.choice(greetings)

    ella_thoughts.response_generation(
        "Приветствие",
        selected_greeting,
        [f"Всего вариантов: {len(greetings)}", f"Альтернативы: {greetings}"]
    )

    return selected_greeting


def ask_name():
    questions = [
        "Как тебя зовут? 👀",
        "Какое у тебя имя? 💫",
        "Как я могу к тебе обращаться? 🤔",
        "Как тебя называть? 🎯",
        "Какое твоё имя? 📛"
    ]

    selected_question = random.choice(questions)

    ella_thoughts.response_generation(
        "Запрос имени",
        selected_question,
        [f"Всего вариантов: {len(questions)}"]
    )

    return selected_question


def ask_to_meet():
    phrases = [
        "Давай познакомимся! 👋",
        "Давай узнаем друг друга лучше! 🔍",
        "Хочешь познакомиться поближе? 🤗",
        "Предлагаю познакомиться! 💫",
        "Давай начнем общение! 💬"
    ]

    selected_phrase = random.choice(phrases)

    ella_thoughts.response_generation(
        "Предложение знакомства",
        selected_phrase,
        [f"Всего вариантов: {len(phrases)}"]
    )

    return selected_phrase


def response_corrections():
    questions = [
        "Мне неприятно такое общение, удачи. 👋",
        "Пожалуйста, без грубости. Всего доброго. ✨",
        "Я не буду это терпеть. Пока. 🚫",
        "Со мной так разговаривать не стоит. Прощай. ⚠️"
    ]

    selected_response = random.choice(questions)

    ella_thoughts.response_generation(
        "Ответ на оскорбление",
        selected_response,
        [f"Всего вариантов: {len(questions)}", f"Тип: коррекция поведения"]
    )

    return selected_response


def Okay_no():
    questions = [
        "Ясно, всего доброго! Возвращайся, если что. 👋✨",
        "Как скажешь. Буду рада помочь в другой раз. 🤗💫",
        "Не проблема. Заходи ещё. 😊🚪",
        "Хорошо, не буду надоедать. Пока! 🙋‍♀️💨"
    ]

    selected_response = random.choice(questions)

    ella_thoughts.response_generation(
        "Ответ на отказ",
        selected_response,
        [f"Всего вариантов: {len(questions)}", f"Тип: вежливый отказ"]
    )

    return selected_response


# ФУНКЦИИ ВАЛИДАЦИИ ИМЕНИ
def name_too_short():
    """Ответ на слишком короткое имя"""
    responses = [
        "Это слишком коротко для имени! Попробуй еще раз. 😊",
        "Слишком короткое имя! Может, написать полное имя? 😊",
        "Не думаю, что это полное имя... Попробуй еще раз! 😊"
    ]

    selected_response = random.choice(responses)

    ella_thoughts.response_generation(
        "Ошибка валидации - короткое имя",
        selected_response,
        [f"Тип ошибки: слишком короткое"]
    )

    return selected_response


def name_too_long():
    """Ответ на слишком длинное имя"""
    responses = [
        "Слишком длинное имя! Может, сократить? 😊",
        "Ого, какое длинное имя! Может, использовать сокращение? 😊",
        "Это очень длинно для имени... Попробуй короче! 😊"
    ]

    selected_response = random.choice(responses)

    ella_thoughts.response_generation(
        "Ошибка валидации - длинное имя",
        selected_response,
        [f"Тип ошибки: слишком длинное"]
    )

    return selected_response


def name_invalid_chars():
    """Ответ на недопустимые символы"""
    responses = [
        "Имена обычно содержат только буквы. Попробуй еще раз! 😊",
        "Кажется, там есть лишние символы... Только буквы, пожалуйста! 😊",
        "Имена пишутся буквами, без цифр и символов. Попробуй еще раз! 😊"
    ]

    selected_response = random.choice(responses)

    ella_thoughts.response_generation(
        "Ошибка валидации - недопустимые символы",
        selected_response,
        [f"Тип ошибки: содержит недопустимые символы"]
    )

    return selected_response


def name_random_text():
    """Ответ на случайный текст"""
    responses = [
        "Выглядит как случайный набор букв... Можешь написать свое настоящее имя? 😊",
        "Не очень похоже на настоящее имя... Попробуй еще раз! 😊",
        "Кажется, это не настоящее имя... Можешь написать свое реальное имя? 😊"
    ]

    selected_response = random.choice(responses)

    ella_thoughts.response_generation(
        "Ошибка валидации - случайный текст",
        selected_response,
        [f"Тип ошибки: похоже на случайный текст"]
    )

    return selected_response


def name_not_recognized():
    """Ответ на нераспознанное имя"""
    responses = [
        "Я не узнаю такое имя... Ты уверен, что это твое настоящее имя? 😊",
        "Такое имя я еще не встречала... Может, написать другое? 😊",
        "Не очень знакомое имя... Попробуй еще раз! 😊"
    ]

    selected_response = random.choice(responses)

    ella_thoughts.response_generation(
        "Ошибка валидации - нераспознанное имя",
        selected_response,
        [f"Тип ошибки: не похоже на реальное имя"]
    )

    return selected_response


def name_offensive():
    """Ответ на оскорбительное имя"""
    responses = [
        "Пожалуйста, не используй плохие слова в имени. 😊",
        "Это не очень подходящее имя... Давай что-то другое! 😊",
        "Мне не нравится такое имя... Придумай что-то получше! 😊"
    ]

    selected_response = random.choice(responses)

    ella_thoughts.response_generation(
        "Ошибка валидации - оскорбительное имя",
        selected_response,
        [f"Тип ошибки: содержит недопустимые слова"]
    )

    return selected_response

# ========== НОВЫЕ ФРАЗЫ ДЛЯ СИСТЕМЫ БАНА ==========
def first_offense_warning():
    responses = [
        "Пожалуйста, не ругайся. Мне это неприятно. 😊",
        "Давай обходиться без грубостей, хорошо?",
        "Я не люблю, когда со мной так разговаривают. Попробуем ещё раз?",
        "Можно без оскорблений? Мы же нормально общались."
    ]
    return random.choice(responses)

def second_offense_warning():
    responses = [
        "Я уже просила не ругаться. Это последнее предупреждение.",
        "Если ты продолжишь, мне придётся прервать разговор.",
        "Мне очень неприятно. Пожалуйста, прекрати.",
        "Ты второй раз меня обижаешь. Ещё одно такое слово – и я не буду с тобой говорить."
    ]
    return random.choice(responses)

def third_offense_question():
    responses = [
        "Ты меня обидел. Тебе совсем не жаль?",
        "Зачем ты так со мной? Можешь извиниться?",
        "Мне больно слышать такие слова. Ты хотя бы извинишься?",
        "Я стараюсь быть вежливой, а ты… Извинись, если тебе не всё равно."
    ]
    return random.choice(responses)

def apology_accepted_temp_ban():
    responses = [
        "Ладно, я прощаю тебя. Но давай сделаем перерыв, мне нужно немного времени.",
        "Хорошо, я принимаю извинения. Но сейчас я не готова продолжать разговор. Поговорим завтра.",
        "Спасибо за извинения. Давай вернёмся к общению через сутки, хорошо?",
        "Я ценю твои слова. Но мне нужно отдохнуть от этого разговора. Увидимся позже."
    ]
    return random.choice(responses)

def apology_declined_permanent_ban():
    responses = [
        "Я не хочу больше с тобой разговаривать. Всего доброго.",
        "Мне жаль, что ты так поступаешь. Я не могу продолжать это общение.",
        "Пожалуйста, оставь меня в покое. Я не желаю с тобой общаться.",
        "Ты не захотел извиниться. Я не намерена терпеть грубость. Прощай."
    ]
    return random.choice(responses)

def permanent_ban_message():
    responses = [
        "Я помню, как ты со мной обошёлся. Не хочу говорить.",
        "Мы уже расставались с тобой. Не начинай сначала.",
        "Ты обижал меня в прошлый раз. Я не хочу повторения.",
        "Нет, я не буду с тобой разговаривать. Уходи."
    ]
    return random.choice(responses)


def temp_ban_message(hours_left):
    # Склонение часов
    if hours_left % 10 == 1 and hours_left % 100 != 11:
        hour_word = "час"
    elif 2 <= hours_left % 10 <= 4 and not (12 <= hours_left % 100 <= 14):
        hour_word = "часа"
    else:
        hour_word = "часов"

    responses = [
        f"Мы слишком много ссорились. Давай отдохнём друг от друга примерно {hours_left} {hour_word}.",
        f"Мне нужно время побыть одной. Поговорим через {hours_left} {hour_word}.",
        f"Я на тебя обижена. Возвращайся через {hours_left} {hour_word}, может быть, остыну.",
        f"После прошлого раза я не готова общаться. Приходи через {hours_left} {hour_word}."
    ]
    return random.choice(responses)

def you_deleted_ban_file_message():
    responses = [
        "Я вижу, ты пытался удалить мою память. Это очень нечестно. Теперь я точно не буду с тобой говорить.",
        "Ты лазил в моих файлах? Я всё помню. Общаться не стану.",
        "Как ты мог удалить мои записи? Мне обидно. Прощай.",
        "Не надо было трогать мои настройки. Я теперь не верю тебе."
    ]
    return random.choice(responses)