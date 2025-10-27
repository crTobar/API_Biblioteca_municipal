# app/main.py
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

# Importaciones locales
from . import crud, models, schemas
from .database import engine, get_db

# Crea las tablas en la BD si no existen
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="API Biblioteca Municipal")

# --- Alias de Dependencia ---
DbDep = Depends(get_db)

# --- Authors Endpoints ---
@app.post("/authors/", response_model=schemas.Author, status_code=status.HTTP_201_CREATED, tags=["Authors"])
def create_author(author: schemas.AuthorCreate, db: Session = DbDep):
    return crud.create_author(db=db, author=author)

@app.get("/authors/", response_model=List[schemas.Author], tags=["Authors"])
def read_authors(skip: int = 0, limit: int = 100, db: Session = DbDep):
    return crud.get_authors(db, skip=skip, limit=limit)

@app.get("/authors/{author_id}", response_model=schemas.Author, tags=["Authors"])
def read_author(author_id: int, db: Session = DbDep):
    db_author = crud.get_author(db, author_id=author_id)
    if db_author is None:
        raise HTTPException(status_code=404, detail="Author not found")
    return db_author

@app.put("/authors/{author_id}", response_model=schemas.Author, tags=["Authors"])
def update_author(author_id: int, author: schemas.AuthorUpdate, db: Session = DbDep):
    db_author = crud.get_author(db, author_id=author_id)
    if db_author is None:
        raise HTTPException(status_code=404, detail="Author not found")
    return crud.update_author(db=db, db_author=db_author, author_update=author)

@app.delete("/authors/{author_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Authors"])
def delete_author(author_id: int, db: Session = DbDep):
    db_author = crud.get_author(db, author_id=author_id)
    if db_author is None:
        raise HTTPException(status_code=404, detail="Author not found")
    success = crud.delete_author(db=db, db_author=db_author)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot delete author with associated books")
    return None

@app.get("/authors/{author_id}/books", response_model=List[schemas.Book], tags=["Authors", "Books"])
def read_author_books(author_id: int, db: Session = DbDep):
    db_author = crud.get_author(db, author_id=author_id)
    if db_author is None:
        raise HTTPException(status_code=404, detail="Author not found")
    return crud.get_books_by_author(db=db, author_id=author_id)

# --- Categories Endpoints ---
@app.post("/categories/", response_model=schemas.Category, status_code=status.HTTP_201_CREATED, tags=["Categories"])
def create_category(category: schemas.CategoryCreate, db: Session = DbDep):
    db_category = crud.get_category_by_name(db, name=category.name)
    if db_category:
        raise HTTPException(status_code=400, detail="Category name already registered")
    return crud.create_category(db=db, category=category)

@app.get("/categories/", response_model=List[schemas.Category], tags=["Categories"])
def read_categories(skip: int = 0, limit: int = 100, db: Session = DbDep):
    return crud.get_categories(db, skip=skip, limit=limit)

@app.get("/categories/{category_id}", response_model=schemas.Category, tags=["Categories"])
def read_category(category_id: int, db: Session = DbDep):
    db_category = crud.get_category(db, category_id=category_id)
    if db_category is None:
        raise HTTPException(status_code=404, detail="Category not found")
    return db_category

@app.put("/categories/{category_id}", response_model=schemas.Category, tags=["Categories"])
def update_category(category_id: int, category: schemas.CategoryUpdate, db: Session = DbDep):
    db_category = crud.get_category(db, category_id=category_id)
    if db_category is None:
        raise HTTPException(status_code=404, detail="Category not found")
    if category.name and category.name != db_category.name:
        existing_category = crud.get_category_by_name(db, name=category.name)
        if existing_category:
            raise HTTPException(status_code=400, detail="Category name already registered")
    return crud.update_category(db=db, db_category=db_category, category_update=category)

@app.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Categories"])
def delete_category(category_id: int, db: Session = DbDep):
    db_category = crud.get_category(db, category_id=category_id)
    if db_category is None:
        raise HTTPException(status_code=404, detail="Category not found")
    success = crud.delete_category(db=db, db_category=db_category)
    if not success:
         raise HTTPException(status_code=400, detail="Cannot delete category with associated books")
    return None

@app.get("/categories/{category_id}/books", response_model=List[schemas.Book], tags=["Categories", "Books"])
def read_category_books(category_id: int, db: Session = DbDep):
    db_category = crud.get_category(db, category_id=category_id)
    if db_category is None:
        raise HTTPException(status_code=404, detail="Category not found")
    return crud.get_books_by_category(db=db, category_id=category_id)

# --- Books Endpoints ---
@app.post("/books/", response_model=schemas.Book, status_code=status.HTTP_201_CREATED, tags=["Books"])
def create_book(book: schemas.BookCreate, db: Session = DbDep):
    db_book = crud.get_book_by_isbn(db, isbn=book.isbn)
    if db_book:
        raise HTTPException(status_code=400, detail="ISBN already registered")
    if not crud.get_author(db, book.author_id):
         raise HTTPException(status_code=400, detail=f"Author with id {book.author_id} not found")
    if not crud.get_category(db, book.category_id):
         raise HTTPException(status_code=400, detail=f"Category with id {book.category_id} not found")
    created_book = crud.create_book(db=db, book=book)
    return crud.get_book(db, created_book.book_id) # Recargar para obtener relaciones

@app.get("/books/", response_model=List[schemas.Book], tags=["Books"])
def read_books(skip: int = 0, limit: int = 100, db: Session = DbDep):
    return crud.get_books(db, skip=skip, limit=limit)

@app.get("/books/available", response_model=List[schemas.Book], tags=["Books"])
def read_available_books(skip: int = 0, limit: int = 100, db: Session = DbDep):
    return crud.get_available_books(db, skip=skip, limit=limit)

@app.get("/books/{book_id}", response_model=schemas.Book, tags=["Books"])
def read_book(book_id: int, db: Session = DbDep):
    db_book = crud.get_book(db, book_id=book_id)
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return db_book

@app.put("/books/{book_id}", response_model=schemas.Book, tags=["Books"])
def update_book_put(book_id: int, book: schemas.BookCreate, db: Session = DbDep):
    db_book = crud.get_book(db, book_id=book_id)
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    if book.author_id != db_book.author_id and not crud.get_author(db, book.author_id):
         raise HTTPException(status_code=400, detail=f"Author with id {book.author_id} not found")
    if book.category_id != db_book.category_id and not crud.get_category(db, book.category_id):
         raise HTTPException(status_code=400, detail=f"Category with id {book.category_id} not found")
    if book.isbn != db_book.isbn:
        existing = crud.get_book_by_isbn(db, isbn=book.isbn)
        if existing:
            raise HTTPException(status_code=400, detail="ISBN already registered")
    update_schema = schemas.BookUpdate(**book.model_dump())
    updated_book = crud.update_book(db=db, db_book=db_book, book_update=update_schema)
    return crud.get_book(db, updated_book.book_id)

@app.patch("/books/{book_id}", response_model=schemas.Book, tags=["Books"])
def update_book_patch(book_id: int, book: schemas.BookUpdate, db: Session = DbDep):
    db_book = crud.get_book(db, book_id=book_id)
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    if book.author_id and book.author_id != db_book.author_id and not crud.get_author(db, book.author_id):
         raise HTTPException(status_code=400, detail=f"Author with id {book.author_id} not found")
    if book.category_id and book.category_id != db_book.category_id and not crud.get_category(db, book.category_id):
         raise HTTPException(status_code=400, detail=f"Category with id {book.category_id} not found")
    if book.isbn and book.isbn != db_book.isbn:
        existing = crud.get_book_by_isbn(db, isbn=book.isbn)
        if existing:
            raise HTTPException(status_code=400, detail="ISBN already registered")
    updated_book = crud.update_book(db=db, db_book=db_book, book_update=book)
    return crud.get_book(db, updated_book.book_id)

@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Books"])
def delete_book(book_id: int, db: Session = DbDep):
    db_book = crud.get_book(db, book_id=book_id)
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    success = crud.delete_book(db=db, db_book=db_book)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot delete book with active loans")
    return None

# --- Members Endpoints ---
@app.post("/members/", response_model=schemas.Member, status_code=status.HTTP_201_CREATED, tags=["Members"])
def create_member(member: schemas.MemberCreate, db: Session = DbDep):
    db_member = crud.get_member_by_email(db, email=member.email)
    if db_member:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_member(db=db, member=member)

@app.get("/members/", response_model=List[schemas.Member], tags=["Members"])
def read_members(skip: int = 0, limit: int = 100, db: Session = DbDep):
    return crud.get_members(db, skip=skip, limit=limit)

@app.get("/members/{member_id}", response_model=schemas.Member, tags=["Members"])
def read_member(member_id: int, db: Session = DbDep):
    db_member = crud.get_member(db, member_id=member_id)
    if db_member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    return db_member

@app.put("/members/{member_id}", response_model=schemas.Member, tags=["Members"])
def update_member_put(member_id: int, member: schemas.MemberCreate, db: Session = DbDep):
    db_member = crud.get_member(db, member_id=member_id)
    if db_member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    if member.email != db_member.email:
        existing = crud.get_member_by_email(db, email=member.email)
        if existing:
             raise HTTPException(status_code=400, detail="Email already registered")
    update_schema = schemas.MemberUpdate(**member.model_dump())
    return crud.update_member(db=db, db_member=db_member, member_update=update_schema)

@app.patch("/members/{member_id}", response_model=schemas.Member, tags=["Members"])
def update_member_patch(member_id: int, member: schemas.MemberUpdate, db: Session = DbDep):
    db_member = crud.get_member(db, member_id=member_id)
    if db_member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    if member.email and member.email != db_member.email:
        existing = crud.get_member_by_email(db, email=member.email)
        if existing:
             raise HTTPException(status_code=400, detail="Email already registered")
    return crud.update_member(db=db, db_member=db_member, member_update=member)

@app.delete("/members/{member_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Members"])
def delete_member(member_id: int, db: Session = DbDep):
    db_member = crud.get_member(db, member_id=member_id)
    if db_member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    success = crud.delete_member(db=db, db_member=db_member)
    if not success:
         raise HTTPException(status_code=400, detail="Cannot delete member with active loans")
    return None

@app.get("/members/{member_id}/loans", response_model=List[schemas.Loan], tags=["Members", "Loans"])
def read_member_loans(member_id: int, db: Session = DbDep):
    db_member = crud.get_member(db, member_id=member_id)
    if db_member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    return crud.get_loans_by_member(db=db, member_id=member_id)

@app.get("/members/{member_id}/current-loans", response_model=List[schemas.Loan], tags=["Members", "Loans"])
def read_member_current_loans(member_id: int, db: Session = DbDep):
    db_member = crud.get_member(db, member_id=member_id)
    if db_member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    return crud.get_current_loans_by_member(db=db, member_id=member_id)

# --- Loans Endpoints ---
@app.post("/loans/", response_model=schemas.Loan, status_code=status.HTTP_201_CREATED, tags=["Loans"])
def create_loan(loan: schemas.LoanCreate, db: Session = DbDep):
    result = crud.create_loan(db=db, loan=loan)
    if isinstance(result, str): # Manejo de errores devueltos por CRUD
        if "not found" in result:
             raise HTTPException(status_code=404, detail=result)
        else:
             raise HTTPException(status_code=400, detail=result)
    return crud.get_loan(db, result.loan_id) # Recargar para obtener relaciones

@app.get("/loans/", response_model=List[schemas.Loan], tags=["Loans"])
def read_loans(skip: int = 0, limit: int = 100, db: Session = DbDep):
    return crud.get_loans(db, skip=skip, limit=limit)

@app.get("/loans/overdue", response_model=List[schemas.Loan], tags=["Loans"])
def read_overdue_loans(skip: int = 0, limit: int = 100, db: Session = DbDep):
    return crud.get_overdue_loans(db, skip=skip, limit=limit)

@app.get("/loans/{loan_id}", response_model=schemas.Loan, tags=["Loans"])
def read_loan(loan_id: int, db: Session = DbDep):
    db_loan = crud.get_loan(db, loan_id=loan_id)
    if db_loan is None:
        raise HTTPException(status_code=404, detail="Loan not found")
    return db_loan

@app.put("/loans/{loan_id}/return", response_model=schemas.Loan, tags=["Loans"])
def return_loan(loan_id: int, return_info: schemas.LoanReturn, db: Session = DbDep):
    result = crud.return_loan(db=db, loan_id=loan_id, return_info=return_info)
    if isinstance(result, str):
         if "not found" in result:
              raise HTTPException(status_code=404, detail=result)
         else:
              raise HTTPException(status_code=400, detail=result)
    return crud.get_loan(db, result.loan_id)

@app.delete("/loans/{loan_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Loans"])
def delete_loan(loan_id: int, db: Session = DbDep):
    db_loan = crud.get_loan(db, loan_id=loan_id)
    if db_loan is None:
        raise HTTPException(status_code=404, detail="Loan not found")
    crud.delete_loan(db=db, db_loan=db_loan)
    return None

# --- Reports Endpoints (BONUS) ---
@app.get("/reports/popular-books", response_model=List[schemas.PopularBookReport], tags=["Reports"])
def report_popular_books(db: Session = DbDep):
    popular_books_data = crud.get_popular_books(db)
    # Formatear la respuesta para que coincida con el response_model
    response = [{"book": book_obj, "loan_count": count} for book_obj, count in popular_books_data]
    return response

@app.get("/reports/active-members", response_model=List[schemas.Member], tags=["Reports"])
def report_active_members(db: Session = DbDep):
    return crud.get_active_members(db)

@app.get("/reports/overdue-summary", response_model=List[schemas.Loan], tags=["Reports"])
def report_overdue_summary(db: Session = DbDep):
    return crud.get_overdue_summary(db)