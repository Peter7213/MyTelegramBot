import sqlalchemy as sq
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    internal_user_id = sq.Column(sq.Integer, primary_key=True)
    external_user_id = sq.Column(sq.String, unique=True, nullable=False)

    word = relationship('User_Word', backref='User')


class Word(Base):
    __tablename__ = 'words'

    id = sq.Column(sq.Integer, primary_key=True)
    word = sq.Column(sq.String(30), unique=True, nullable=False)
    translation = sq.Column(sq.String(50), nullable=False)
    example = sq.Column(sq.Text, nullable=True)
    is_local = sq.Column(sq.Boolean, default=True, nullable=False)

    user = relationship('User_Word', backref='Word')

    def __str__(self):
        return f'{self.id}'


class User_Word(Base):
    __tablename__ = 'users_words'

    id = sq.Column(sq.Integer, primary_key=True)
    internal_user_id = sq.Column(sq.Integer, sq.ForeignKey('users.internal_user_id'), nullable=False)
    word_id = sq.Column(sq.Integer, sq.ForeignKey('words.id'), nullable=False)
    word_counter = sq.Column(sq.Integer, default=0, nullable=False)



def create_tables(engine):
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)