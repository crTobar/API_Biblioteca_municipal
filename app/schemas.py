from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal
from enum import Enum

# --- Enums (para validación en endpoints) ---
class MembershipStatusEnum(str, Enum):
    active = 'active'
    suspended = 'suspended'
    expired = 'expired'

class LoanStatusEnum(str, Enum):
    active = 'active'
    returned = 'returned'
    overdue = 'overdue'

# --- Author Schemas ---
class AuthorBase(BaseModel):
    first_name: str
    last_name: str
    birth_date: Optional[date] = None
    nationality: Optional[str] = None
    biography: Optional[str] = None

class AuthorCreate(AuthorBase):
    pass

class AuthorUpdate(BaseModel): # Usamos BaseModel para que todo sea opcional
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    birth_date: Optional[date] = None
    nationality: Optional[str] = None
    biography: Optional[str] = None

class Author(AuthorBase): # Schema de Lectura
    author_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# --- Category Schemas ---
class CategoryBase(BaseModel):
    name: str
    description: Optional[str] = None

class CategoryCreate(CategoryBase):
    pass

class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

class Category(CategoryBase):
    category_id: int
    # books: List['Book'] = []

    class Config:
        from_attributes = True

# --- Book Schemas ---
class BookBase(BaseModel):
    isbn: str = Field(..., max_length=13)
    title: str = Field(..., max_length=300)
    author_id: int
    category_id: int
    publication_year: Optional[int] = None
    publisher: Optional[str] = Field(None, max_length=200)
    total_copies: int = Field(..., gt=0) # Debe ser mayor que 0
    available_copies: Optional[int] = None # Se calcula o iguala a total_copies
    pages: Optional[int] = Field(None, gt=0)
    language: Optional[str] = Field(None, max_length=50)

class BookCreate(BookBase):
    pass # available_copies se manejará en CRUD

class BookUpdate(BaseModel):
    isbn: Optional[str] = Field(None, max_length=13)
    title: Optional[str] = Field(None, max_length=300)
    author_id: Optional[int] = None
    category_id: Optional[int] = None
    publication_year: Optional[int] = None
    publisher: Optional[str] = Field(None, max_length=200)
    total_copies: Optional[int] = Field(None, gt=0)
    available_copies: Optional[int] = Field(None, ge=0) # Puede ser 0
    pages: Optional[int] = Field(None, gt=0)
    language: Optional[str] = Field(None, max_length=50)

class Book(BookBase): # Schema de Lectura
    book_id: int
    author: Author # Mostrar datos del autor anidados
    category: Category # Mostrar datos de la categoría anidados

    class Config:
        from_attributes = True

# --- Member Schemas ---
class MemberBase(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str
    phone: Optional[str] = Field(None, max_length=30) # Aumentado a 30
    address: Optional[str] = None
    membership_status: Optional[MembershipStatusEnum] = MembershipStatusEnum.active
    birth_date: Optional[date] = None

class MemberCreate(MemberBase):
    pass

class MemberUpdate(BaseModel):
    email: Optional[EmailStr] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = Field(None, max_length=30) # Aumentado a 30
    address: Optional[str] = None
    membership_status: Optional[MembershipStatusEnum] = None
    birth_date: Optional[date] = None

class Member(MemberBase):
    member_id: int
    membership_date: date
    # loans: List['Loan'] = []

    class Config:
        from_attributes = True

# --- Loan Schemas ---
class LoanBase(BaseModel):
    book_id: int
    member_id: int
    due_date: date
    status: Optional[LoanStatusEnum] = LoanStatusEnum.active
    fine_amount: Optional[Decimal] = Field(0.00, ge=0)

class LoanCreate(LoanBase):
    pass # loan_date y status se manejan en CRUD/modelo

class LoanReturn(BaseModel): # Schema específico para la devolución
    return_date: datetime = Field(default_factory=datetime.now)

class LoanUpdate(BaseModel): # Para PATCH si se necesita, aunque menos común
    due_date: Optional[date] = None
    status: Optional[LoanStatusEnum] = None
    fine_amount: Optional[Decimal] = Field(None, ge=0)

class Loan(LoanBase):
    loan_id: int
    loan_date: datetime
    return_date: Optional[datetime] = None
    book: 'BookSimple' # Usamos Forward Reference con string
    member: 'MemberSimple' # Usamos Forward Reference con string

    class Config:
        from_attributes = True

# --- Schemas Simplificados para Anidación en Loan ---
class BookSimple(BaseModel):
    book_id: int
    title: str
    isbn: str
    class Config:
        from_attributes = True

class MemberSimple(BaseModel):
    member_id: int
    first_name: str
    last_name: str
    email: EmailStr
    class Config:
        from_attributes = True

# Actualizar referencias para Pydantic v2
Loan.model_rebuild()

# --- Schemas para endpoints de Reportes (BONUS) ---

# Schema simplificado para mostrar info del libro en el reporte
class BookReport(BaseModel):
    book_id: int
    title: str
    isbn: str
    # Puedes añadir más campos del libro si los necesitas
    class Config:
        from_attributes = True

# Schema principal para la respuesta del reporte de libros populares
class PopularBookReport(BaseModel):
    book: BookReport
    loan_count: int