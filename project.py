from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    ForeignKey,
    func
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

engine = create_engine("sqlite:///library.db", echo=True)

print(engine)

Base = declarative_base()

class Author(Base):
    __tablename__ = "authors"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    birth_year = Column(Integer)

    books = relationship("Book", back_populates="author")

    def __repr__(self):
        return f"Author(id={self.id}, name='{self.name}')"

class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    year = Column(Integer)

    author_id = Column(Integer, ForeignKey("authors.id"))

    author = relationship("Author", back_populates="books")

    def __repr__(self):
        return f"Book(id={self.id}, title='{self.title}', year={self.year})"

Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)
session = Session()
author1 = Author(name="Лев Толстой", birth_year=1828)
author2 = Author(name="Джордж Оруэлл", birth_year=1903)
author3 = Author(name="Рэй Брэдбери", birth_year=1920)

session.add_all([author1, author2, author3])
session.commit()

books = [
    Book(title="Война и мир", year=1869, author_id=author1.id),
    Book(title="Анна Каренина", year=1877, author_id=author1.id),
    Book(title="1984", year=1949, author_id=author2.id),
    Book(title="Скотный двор", year=1945, author_id=author2.id),
    Book(title="451 градус по Фаренгейту", year=1953, author_id=author3.id),
]

session.add_all(books)
session.commit()

print("\nВсе авторы:")
for author in session.query(Author).all():
    print(author.name)
author = session.query(Author).filter_by(name="Джордж Оруэлл").first()

if author:
    author.name = "George Orwell"
    session.commit()

print("\nИмя автора изменено.")

book_to_delete = session.query(Book).filter_by(
    title="Скотный двор"
).first()

if book_to_delete:
    session.delete(book_to_delete)
    session.commit()
print("Книга удалена.")
print("\nКниги по году (от новых к старым):")
books_sorted = session.query(Book).order_by(Book.year.desc()).all()

for book in books_sorted:
    print(book.title, "-", book.year)
print("\nКниги после 1950 года:")
recent_books = session.query(Book).filter(Book.year > 1950).all()

for book in recent_books:
    print(book.title, "-", book.year)
print("\nПоиск автора:")
found_author = session.query(Author).filter_by(
    name="George Orwell"
).first()
print(found_author)

books_count = session.query(func.count(Book.id)).scalar()
print("\nКоличество книг:", books_count)

print("\nПервые 3 книги по алфавиту:")
first_three = (
    session.query(Book)
    .order_by(Book.title)
    .limit(3)
    .all()
)

for book in first_three:
    print(book.title)
session.close()