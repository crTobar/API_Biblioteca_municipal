from sqlalchemy import (Column, Integer, String, Text, Date, TIMESTAMP, Numeric,
                        Boolean, ForeignKey, Index)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func # Para server_default='now()'
from .database import Base

class Author(Base):
    __tablename__ = "authors"
    
    author_id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    birth_date = Column(Date)
    nationality = Column(String(100))
    biography = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relación: Un autor tiene muchos libros
    books = relationship("Book", back_populates="author")

class Category(Base):
    __tablename__ = "categories"
    
    category_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text)
    
    # Relación: Una categoría tiene muchos libros
    books = relationship("Book", back_populates="category")

class Book(Base):
    __tablename__ = "books"
    
    book_id = Column(Integer, primary_key=True, index=True)
    isbn = Column(String(13), unique=True, nullable=False, index=True)
    title = Column(String(300), nullable=False, index=True)
    
    # Foreign Keys
    author_id = Column(Integer, ForeignKey("authors.author_id"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.category_id"), nullable=False)
    
    publication_year = Column(Integer)
    publisher = Column(String(200))
    total_copies = Column(Integer, default=1, nullable=False)
    available_copies = Column(Integer, default=1, nullable=False)
    pages = Column(Integer)
    language = Column(String(50))
    
    # Relaciones inversas
    author = relationship("Author", back_populates="books")
    category = relationship("Category", back_populates="books")
    loans = relationship("Loan", back_populates="book")

class Member(Base):
    __tablename__ = "members"
    
    member_id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone = Column(String(30))
    address = Column(Text)
    membership_date = Column(Date, default=func.current_date())
    membership_status = Column(String(50), default='active') # 'active', 'suspended', 'expired'
    birth_date = Column(Date)
    
    # Relación: Un miembro tiene muchos préstamos
    loans = relationship("Loan", back_populates="member")

class Loan(Base):
    __tablename__ = "loans"
    
    loan_id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    book_id = Column(Integer, ForeignKey("books.book_id"), nullable=False)
    member_id = Column(Integer, ForeignKey("members.member_id"), nullable=False)
    
    loan_date = Column(TIMESTAMP, server_default=func.now())
    due_date = Column(Date, nullable=False)
    return_date = Column(TIMESTAMP, nullable=True) # Se llena al devolver
    status = Column(String(50), default='active') # 'active', 'returned', 'overdue'
    fine_amount = Column(Numeric(8, 2), default=0.00)
    
    # Relaciones inversas
    book = relationship("Book", back_populates="loans")
    member = relationship("Member", back_populates="loans")

# Índices adicionales para búsquedas frecuentes
#Index('ix_books_title', Book.title)
#Index('ix_members_last_name', Member.last_name)