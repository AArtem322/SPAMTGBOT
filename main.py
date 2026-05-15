from telebot import TeleBot
import telebot
from telebot import types
from telebot.apihelper import verify_user
from telebot.types import ChatPermissions


telegram_token = "your_api_token"
bot = telebot.TeleBot(telegram_token)
bot = TeleBot(telegram_token)

stop_words = [
    "http://",
    "https://",
    "t.me/",
    "купить",
    "акция"
]

verif_user = {}


@bot.message_handler(commands=['start'])
def send_welcome(message):
    """
    Обработчик команды /start.
    """
    bot.send_message(message.chat.id, "Привет! Я бот для защиты группы от спама и спам-ботов.")


@bot.message_handler(commands=['help'])
def send_help(message):
    """
    Обработчик команды /help
    """
    bot.send_message(message.chat.id, "Я умею проверять новых участников и удалять спам\n"
                                      "Команды:\n/start\n/help\n/rules")


@bot.message_handler(commands=['rules'])
def rules(message):
    """
    Обработчик команды /rules.
    """
    bot.send_message(message.chat.id,
                     "Правила группы:\n"
                     "1. Без спама\n"
                     "2. Уважайте участников\n"
                     "3. Не размещайте ссылки")


@bot.message_handler(content_types=['new_chat_members'])
def new_member(message):
    """
    Обработчик, инициализирующий проверку новых пользователей.
    """
    chat_id = message.chat.id
    for user in message.new_chat_members:
        user_id = user.id

        bot.restrict_chat_member(
            chat_id,
            user_id,
            permissions=ChatPermissions(can_send_messages=False)
        )
        markup = telebot.types.InlineKeyboardMarkup()
        btn1 = telebot.types.InlineKeyboardButton("Я человек", callback_data=f"verify:{user_id}")
        markup.add(btn1)

        msg = bot.send_message(chat_id,
                               f"Добро пожаловать, {user.first_name}! Нажмите кнопку ниже, чтобы пройти проверку.",
                               reply_markup=markup)

        verif_user[user_id] = {
            "message_id": msg.message_id,
            "chat_id": chat_id
        }


@bot.callback_query_handler(func=lambda call: call.data.startswith("verify:"))
def verify_callback(call):
    """
    Обработчик, инициализирующий проверку прохождения верификации пользователя.
    """
    chat_id = call.message.chat.id
    user_id = int(call.data.split(":")[1])
    if call.from_user.id != user_id:
        bot.answer_callback_query(call.id, "Эта кнопка не для вас!")
        return
    bot.restrict_chat_member(
        chat_id,
        user_id,
        permissions=ChatPermissions(
            can_send_messages=True,
            can_send_media_messages=True,
            can_send_polls=True,
            can_send_other_messages=True,
            can_add_web_page_previews=True,
            can_invite_users=True
        )
    )

    bot.answer_callback_query(call.id, "Проверка пройдена")
    bot.send_message(chat_id, f"{call.from_user.first_name} прошел проверку")

    try:
        bot.delete_message(chat_id, int(call.message.message_id))
    except Exception as e:
        print(e)

    if user_id in verif_user:
        del verif_user[user_id]


@bot.message_handler(func=lambda message: True, content_types=['text'])
def spam_check(message):
    """
    Обработчик, осущевстляющий проверку текста пользователя на спам.
    """
    text = message.text.lower()
    user_name = message.from_user.first_name

    for word in stop_words:
        if word in text:
            try:
                bot.delete_message(message.chat.id, message.message_id)
                bot.send_message(
                    message.chat.id,
                    f"Сообщение от {user_name} удалено как спам."
                )
            except Exception as e:
                print(e)
            break


print("Бот запущен")
bot.infinity_polling()
