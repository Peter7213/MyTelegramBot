import sqlalchemy
from sqlalchemy.orm import sessionmaker
import requests

from models import User, Word, User_Word

DSN = 'postgresql://postgres:Uberion@localhost:5432/BotDB'
engine = sqlalchemy.create_engine(DSN)

Session = sessionmaker(bind=engine)
session = Session()

def add_user(external_user_id):                                      #Создает пользователя. Помещает его id в БД
    users = session.query(User).all()                                #Для проверки, что пользователя еще нет
    check_list = []
    for u in users:
        check_list.append(u.external_user_id)
    if str(external_user_id) not in check_list:
        user_log = User(external_user_id=external_user_id)
        session.add(user_log)
        session.commit()
        internal_user_id = user_log.internal_user_id                #Достаточно обратится к id вызвав искомые данные как метод

        for w in session.query(Word).filter(Word.is_local == True).all():           #Добавление связки слова и пользователя
            word_id = w.id
            word_db = User_Word(internal_user_id=internal_user_id, word_id=word_id)
            session.add(word_db)

        session.commit()
        return internal_user_id

    else:
        q = session.query(User).filter(User.external_user_id == external_user_id).first()
        internal_user_id = q.internal_user_id
        return internal_user_id


def add_word_system(words_dict):                     #Добавление слов в таблицу системой
    words_examples = make_an_example(words_dict)
    for word, translation in words_dict.items():
        example = words_examples[word]
        word_db = Word(word=word, translation=translation, example=example, is_local=True)
        session.add(word_db)
    session.commit()


def make_an_example(words_dict):                    #Добавляет пример если есть
    words_examples = {}
    for word in words_dict.keys():
        words_examples.setdefault(word, 'None')
        url = f'https://api.dictionaryapi.dev/api/v2/entries/en/{word}'
        response = requests.get(url)
        resp_json = response.json()[0]['meanings']
        for x in resp_json[0]['definitions']:
            if 'example' in x:
                words_examples.update({word: x['example']})
                break

    return words_examples



# create_tables(engine)                                     #Создание таблицы. РАЗКОММЕНТИРОВАТЬ
# add_word_system({'copper':"медь",'horseman':"всадник",'on':"на",'shore':"берег",'desert':"пустыня",'wave':"волна",
#                  'stand':"стоять",'he':"он",'thought':"мысль",'great':"великий",'full':"полный",
#                  'and':"и",'watch':"смотреть",'far':"далеко",'before':"перед",'wide':"широкий",'river':"река",
#                  'run':"бежать",'poor':"бедный",'boat':"лодка",'upon':"по",'she':"она",'swim':"плыть",'alone':"один",
#                  'moss':"мох",'drown':"тонуть",'hut':"хижина",'here':"здесь",'there':"там",'shelter':"убежище",'miserable':"жалкий",
#                  'alien':"чужой",'forest':"лес",'unknown':"неизвестный",'ray':"луч",'in':"в",'fog':"туман",'hidden':"спрятанный",
#                  'sun':"солнце",'noise':"шум",'around':"вокруг"})
session.close()