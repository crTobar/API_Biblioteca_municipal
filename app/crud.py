from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, case
from . import models, schemas
from datetime import date, datetime, timedelta
from decimal import Decimal

# --- Utils ---
def update_db_item(db_item, update_data):
    update_data_dict = update_data.model_dump(exclude_unset=True)
    for key, value in update_data_dict.items():
        setattr(db_item, key, value)
    return db_item

# --- CRUD Authors ---
def get_author(db: Session, author_id: int):
    return db.query(models.Author).filter(models.Author.author_id == author_id).first()

def get_authors(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Author).offset(skip).limit(limit).all()

def create_author(db: Session, author: schemas.AuthorCreate):
    db_author = models.Author(**author.model_dump())
    db.add(db_author)
    db.commit()
    db.refresh(db_author)
    return db_author

def update_author(db: Session, db_author: models.Author, author_update: schemas.AuthorUpdate):
    db_author = update_db_item(db_author, author_update)
    db.commit()
    db.refresh(db_author)
    return db_author

def delete_author(db: Session, db_author: models.Author):
    # BONUS: Verificar si tiene libros asociados ANTES de borrar
    if db_author.books:
        return False # Indicar que no se puede borrar
    db.delete(db_author)
    db.commit()
    return True

# --- CRUD Categories ---
def get_category(db: Session, category_id: int):
    return db.query(models.Category).filter(models.Category.category_id == category_id).first()

def get_category_by_name(db: Session, name: str):
    return db.query(models.Category).filter(func.lower(models.Category.name) == func.lower(name)).first()

def get_categories(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Category).order_by(models.Category.name).offset(skip).limit(limit).all()

def create_category(db: Session, category: schemas.CategoryCreate):
    db_category = models.Category(**category.model_dump())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

def update_category(db: Session, db_category: models.Category, category_update: schemas.CategoryUpdate):
    db_category = update_db_item(db_category, category_update)
    db.commit()
    db.refresh(db_category)
    return db_category

def delete_category(db: Session, db_category: models.Category):
    # Podrías añadir verificación si tiene libros
    if db_category.books:
         return False
    db.delete(db_category)
    db.commit()
    return True

# --- CRUD Books ---
def get_book(db: Session, book_id: int):
    # Usar joinedload para cargar autor y categoría eficientemente
    return db.query(models.Book).options(
        joinedload(models.Book.author),
        joinedload(models.Book.category)
    ).filter(models.Book.book_id == book_id).first()

def get_book_by_isbn(db: Session, isbn: str):
    return db.query(models.Book).filter(models.Book.isbn == isbn).first()

def get_books(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Book).options(
        joinedload(models.Book.author),
        joinedload(models.Book.category)
    ).order_by(models.Book.title).offset(skip).limit(limit).all()

def create_book(db: Session, book: schemas.BookCreate):
    available = book.total_copies 
    book_data = book.model_dump(exclude={'available_copies'}) 
    db_book = models.Book(**book_data, available_copies=available) 
    
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

def update_book(db: Session, db_book: models.Book, book_update: schemas.BookUpdate):
    # Lógica especial si se actualiza total_copies
    update_data = book_update.model_dump(exclude_unset=True)
    if 'total_copies' in update_data:
        # Ajustar available_copies si total_copies cambia
        # (Esto es simplificado, en un sistema real podría ser más complejo)
        diff = update_data['total_copies'] - db_book.total_copies
        db_book.available_copies = max(0, db_book.available_copies + diff) # Asegurar no negativo

    db_book = update_db_item(db_book, book_update)
    db.commit()
    db.refresh(db_book)
    return db_book

def delete_book(db: Session, db_book: models.Book):
    # BONUS: Verificar si tiene préstamos activos
    active_loans = db.query(models.Loan).filter(
        models.Loan.book_id == db_book.book_id,
        models.Loan.status == 'active'
    ).count()
    if active_loans > 0:
        return False
    db.delete(db_book)
    db.commit()
    return True

# --- CRUD Members ---
def get_member(db: Session, member_id: int):
    return db.query(models.Member).filter(models.Member.member_id == member_id).first()

def get_member_by_email(db: Session, email: str):
    return db.query(models.Member).filter(models.Member.email == email).first()

def get_members(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Member).order_by(models.Member.last_name, models.Member.first_name).offset(skip).limit(limit).all()

def create_member(db: Session, member: schemas.MemberCreate):
    db_member = models.Member(**member.model_dump())
    db.add(db_member)
    db.commit()
    db.refresh(db_member)
    return db_member

def update_member(db: Session, db_member: models.Member, member_update: schemas.MemberUpdate):
    db_member = update_db_item(db_member, member_update)
    db.commit()
    db.refresh(db_member)
    return db_member

def delete_member(db: Session, db_member: models.Member):
    # Podrías verificar si tiene préstamos activos
    active_loans = db.query(models.Loan).filter(
        models.Loan.member_id == db_member.member_id,
        models.Loan.status == 'active'
    ).count()
    if active_loans > 0:
        return False # O decidir qué hacer (ej. cancelar préstamos)
    db.delete(db_member)
    db.commit()
    return True

# --- CRUD Loans ---
def get_loan(db: Session, loan_id: int):
    return db.query(models.Loan).options(
        joinedload(models.Loan.book).joinedload(models.Book.author), # Cargar libro y su autor
        joinedload(models.Loan.member) # Cargar miembro
    ).filter(models.Loan.loan_id == loan_id).first()

def get_loans(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Loan).options(
        joinedload(models.Loan.book), joinedload(models.Loan.member)
    ).order_by(models.Loan.loan_date.desc()).offset(skip).limit(limit).all()

def create_loan(db: Session, loan: schemas.LoanCreate):
    # LÓGICA DE NEGOCIO: Verificar disponibilidad y decrementar
    db_book = get_book(db, loan.book_id)
    db_member = get_member(db, loan.member_id)

    if not db_book: return "Book not found"
    if not db_member: return "Member not found"
    if db_member.membership_status != 'active': return "Member not active"
    if db_book.available_copies <= 0: return "No available copies"

    # Crear préstamo y actualizar copias EN LA MISMA TRANSACCIÓN
    db_book.available_copies -= 1
    # Calcular due_date si no se proporciona (ej. 15 días)
    due_date = loan.due_date if loan.due_date else date.today() + timedelta(days=15)
    
    db_loan = models.Loan(
        book_id=loan.book_id,
        member_id=loan.member_id,
        due_date=due_date,
        status='active' # Asegurar status inicial
    )
    db.add(db_loan)
    db.commit()
    db.refresh(db_loan)
    return db_loan # Devolver el préstamo creado

def return_loan(db: Session, loan_id: int, return_info: schemas.LoanReturn):
    # LÓGICA DE NEGOCIO: Actualizar estado, fecha, incrementar copias, calcular multa
    db_loan = get_loan(db, loan_id)
    if not db_loan: return "Loan not found"
    if db_loan.status == 'returned': return "Loan already returned"

    db_book = db_loan.book # Ya cargado por get_loan con joinedload
    if not db_book: return "Associated book not found (data integrity issue!)"

    # Actualizar estado y fecha de devolución
    db_loan.status = 'returned'
    db_loan.return_date = return_info.return_date

    # Incrementar copias disponibles
    db_book.available_copies += 1

    # Calcular multa (BONUS)
    if db_loan.return_date.date() > db_loan.due_date:
        days_overdue = (db_loan.return_date.date() - db_loan.due_date).days
        fine_per_day = Decimal("10.00") # Ejemplo de multa
        db_loan.fine_amount = days_overdue * fine_per_day
        # Podrías actualizar el estado a 'overdue' también si no se pagó la multa
    
    db.commit()
    db.refresh(db_loan)
    return db_loan

def delete_loan(db: Session, db_loan: models.Loan):
    # Considerar si realmente se deben borrar préstamos o solo marcarlos como cancelados
    # Si se borra un préstamo activo, ¿se deberían restaurar las copias?
    if db_loan.status == 'active':
        db_book = db_loan.book
        if db_book:
            db_book.available_copies += 1
            
    db.delete(db_loan)
    db.commit()
    return True # Indicar éxito

# --- Funciones para Endpoints Relacionales y Especiales ---
def get_books_by_author(db: Session, author_id: int):
    return db.query(models.Book).filter(models.Book.author_id == author_id).all()

def get_books_by_category(db: Session, category_id: int):
    return db.query(models.Book).filter(models.Book.category_id == category_id).all()

def get_available_books(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Book).filter(models.Book.available_copies > 0).offset(skip).limit(limit).all()

def get_loans_by_member(db: Session, member_id: int):
    return db.query(models.Loan).filter(models.Loan.member_id == member_id).order_by(models.Loan.loan_date.desc()).all()

def get_current_loans_by_member(db: Session, member_id: int):
    return db.query(models.Loan).filter(
        models.Loan.member_id == member_id,
        models.Loan.status == 'active' # O incluir 'overdue'
    ).all()

def get_overdue_loans(db: Session, skip: int = 0, limit: int = 100):
    # Un préstamo está vencido si hoy es después de due_date Y no ha sido devuelto
    today = date.today()
    return db.query(models.Loan).filter(
        models.Loan.due_date < today,
        models.Loan.status != 'returned' # O explícitamente status == 'overdue' o 'active'
    ).offset(skip).limit(limit).all()

# --- Funciones para Reportes (BONUS) ---
# Estas podrían requerir SQL más complejo o agregaciones
def get_popular_books(db: Session, limit: int = 10):
    # Contar préstamos por libro y ordenar
    return db.query(
        models.Book, func.count(models.Loan.loan_id).label('loan_count')
    ).join(models.Loan).group_by(models.Book.book_id).order_by(func.count(models.Loan.loan_id).desc()).limit(limit).all()

def get_active_members(db: Session):
    # Miembros que tienen al menos un préstamo activo
    return db.query(models.Member).join(models.Loan).filter(models.Loan.status == 'active').distinct().all()

def get_overdue_summary(db: Session):
     # Préstamos vencidos con detalles (requiere cálculo de multa si no está guardada)
    today = date.today()
    # Actualizar estado a 'overdue' si corresponde (se podría hacer en un job periódico)
    db.query(models.Loan).filter(
        models.Loan.due_date < today,
        models.Loan.status == 'active'
    ).update({models.Loan.status: 'overdue'}, synchronize_session=False)
    db.commit()
    
    # Devolver préstamos ahora marcados como 'overdue'
    return db.query(models.Loan).filter(models.Loan.status == 'overdue').all()