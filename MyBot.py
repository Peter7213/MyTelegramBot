import telebot
from telebot import types, custom_filters
from telebot.handler_backends import StatesGroup, State
from Bot_Library import add_user
from Appendages import pulling_words, target_word_translation, delete_word, check_new_word, add_new_word_for_user, up_the_counter
import random
token = 'TOKEN'
bot = telebot.TeleBot(token)

class SetStage(StatesGroup):                             #Чтобы определить этап обработки и передать переменные в другие ф-ции

    #Стадии
    game_state = State()
    word_removal_state = State()
    word_addition_state = State()
    word_translation_state = State()

    #Для памяти
    internal_user_id = State()
    target_word = State()
    word_example = State()
    words_buttons = State()
    new_word = State()
    restart_game = State()

@bot.message_handler(commands=['start'])
def greetings(message):
    bot.send_message(message.chat.id, f'Добрый день. Этот тестовый бот был создан для изучения слов'
                                      f'английского языка. Введите "/game" чтобы начать общение.')

@bot.message_handler(commands=['game'])
def game_start(message):
    external_user_id = message.from_user.id
    internal_user_id = add_user(str(external_user_id))                                                   #Добавление пользователя в БД если не существует
    offered_words_list = pulling_words(str(internal_user_id))                                              #Связь с БД, получение списка слов

    markup = types.ReplyKeyboardMarkup(row_width=2)
    target_word = random.choice(offered_words_list)

    word_russian, word_example = target_word_translation(target_word)

    words_buttons = [types.KeyboardButton(word) for word in offered_words_list]
    add_word_button = types.KeyboardButton("Добавить слово")
    delete_button = types.KeyboardButton("Удалить слово")
    skip_button = types.KeyboardButton("Пропустить")

    bot.set_state(message.from_user.id, SetStage.game_state, message.chat.id)
    with bot.retrieve_data(message.from_user.id, message.chat.id) as data:              #Чтобы передать переменные в другие ф-ции
        data['restart_game'] = message                                                    #Для повторного запуска игры из функций
        data['target_word'] = target_word
        data['word_example'] = word_example
        data['words_buttons'] = words_buttons
        data['internal_user_id'] = internal_user_id

    markup.add(*words_buttons, add_word_button, delete_button, skip_button)
    bot.send_message(message.chat.id, f'Угадайте слово: {word_russian}', reply_markup=markup)

@bot.message_handler(content_types=['text'], state=SetStage.game_state)
def message_reply(message):
    with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
        target_word = data['target_word']
        word_example = data['word_example']
        words_buttons = data['words_buttons']
        game = data['restart_game']
        internal_user_id = data['internal_user_id']

    if message.text == target_word:
        bot.send_message(message.chat.id, f'Ответ правильный')
        up_the_counter(target_word, internal_user_id)
        if word_example != 'None':
            bot.send_message(message.chat.id, f'Пример использования: {word_example}')
        game_start(message)

    if message.text == "Удалить слово":
        bot.set_state(message.from_user.id, SetStage.word_removal_state, message.chat.id)
        markup = types.ReplyKeyboardMarkup(row_width=2)
        cancel_button = types.KeyboardButton("Отмена")
        markup.add(*words_buttons, cancel_button)
        bot.send_message(message.chat.id, f'Какое слово нужно удалить?', reply_markup=markup)
        return

    if message.text == 'Добавить слово':
        bot.set_state(message.from_user.id, SetStage.word_addition_state, message.chat.id)
        markup = types.ReplyKeyboardRemove()
        bot.send_message(message.chat.id, f'Введите новое слово на английском', reply_markup=markup)
        return

    if message.text == 'Пропустить':
        game_start(game)
        return

    if message.text != target_word:
        bot.send_message(message.chat.id, f'Ответ неверный')
        bot.send_message(message.chat.id, f'Попробуйте еще раз')


@bot.message_handler(content_types=['text'], state=SetStage.word_removal_state)
def remove_word(message):
    with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
        game = data['restart_game']
        internal_user_id = data['internal_user_id']

    if message.text == 'Отмена':
        bot.send_message(message.chat.id, f'Ну и фиг с вами')
        game_start(game)
    else:
        delete_word(message.text, internal_user_id)
        bot.send_message(message.chat.id, f'Слово удалено')
        game_start(game)


@bot.message_handler(content_types=['text'], state=SetStage.word_addition_state)
def add_new_word(message):
    adapted_word = str(message.text).lower()
    if check_new_word(adapted_word) == 'not OK':
        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            game = data['restart_game']
        bot.send_message(message.chat.id, f'Недопустимое слово')
        game_start(game)
        return

    with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
        data['new_word'] = adapted_word
    bot.set_state(message.from_user.id, SetStage.word_translation_state, message.chat.id)
    bot.send_message(message.chat.id, f'Ведите перевод слова')

@bot.message_handler(content_types=['text'], state=SetStage.word_translation_state)
def add_nw_translation(message):
    adapted_translation = str(message.text).lower()
    with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
        adapted_word = data['new_word']
        internal_user_id = data['internal_user_id']
        game = data['restart_game']

    total_words = add_new_word_for_user(adapted_word, adapted_translation, internal_user_id)
    bot.send_message(message.chat.id, f'Слово {adapted_word} добавлено')
    bot.send_message(message.chat.id, f'Вы изучаете уже {total_words} слов(а)')
    game_start(game)




bot.add_custom_filter(custom_filters.StateFilter(bot))




if __name__ == '__main__':
    print('Bot ready')
    bot.polling()
