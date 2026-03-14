import requests
import random
from models import Word, User_Word
import sqlalchemy
from sqlalchemy.orm import sessionmaker

DSN = 'postgresql://postgres:Uberion@localhost:5432/BotDB'
engine = sqlalchemy.create_engine(DSN)



Session = sessionmaker(bind=engine)
session = Session()

def pulling_words(internal_user_id):                                            #Рандомизатор слов
    allowed_words_list = []
    tables_joined = session.query(Word).join(User_Word).filter(User_Word.internal_user_id == internal_user_id).all()
    for x in tables_joined:                                             #Проверка, что слово связано с пользователем
        allowed_words_list.append(x.word)
    offered_words_list = []
    count = 4
    while count > 0:
        word = random.choice(allowed_words_list)
        if word not in offered_words_list:
            offered_words_list.append(word)
            count -= 1
    return offered_words_list


def target_word_translation(target_word):                                           #Добавление перевода целевому слову
    response = session.query(Word).filter(Word.word == target_word).one()
    return response.translation, response.example


def delete_word(word, internal_user_id):                                            #Удаление слова
    w = session.query(Word).filter(Word.word == word).one()
    del_id = (session.query(User_Word).filter(User_Word.word_id == w.id)
              .filter(User_Word.internal_user_id == internal_user_id).first())
    session.delete(del_id)
    session.commit()

def check_new_word(adapted_word):                                                   #Проверка существования нового слово через API сайта переводчика
    url = f'https://api.dictionaryapi.dev/api/v2/entries/en/{adapted_word}'
    response = requests.get(url)
    w_list = []
    for w in session.query(Word.word).all():                                        #Проверка отсутствия нового слова в БД
        word_to_list = w[0]
        w_list.append(word_to_list)
    if 'message' in response.json() or adapted_word in w_list:                 #Проверка существует ли слово и нет ли его в БД
        return 'not OK'
    else:
        return 'OK'

def add_new_word_for_user(new_word, translation, internal_user_id):
    word_db = Word(word=new_word.lower(), translation=translation.lower(), example='None', is_local=False)
    session.add(word_db)
    find_id = session.query(Word).filter(Word.word == new_word).one()
    word_id = find_id.id
    add_connection_nw = User_Word(internal_user_id=internal_user_id, word_id=word_id)
    session.add(add_connection_nw)
    session.commit()
    number_of_words = session.query(User_Word).filter(User_Word.internal_user_id == internal_user_id).all()
    return (len(number_of_words))

def up_the_counter(word, internal_user_id):                                     #Счетчик использования слова
    word_record = session.query(Word).filter(Word.word == word).first()
    connection_record = (session.query(User_Word).filter(User_Word.word_id == word_record.id)
                         .filter(User_Word.internal_user_id == internal_user_id).first())
    connection_record.word_counter += 1
    if connection_record.word_counter == 5:
        session.delete(connection_record)
    session.commit()

session.close()