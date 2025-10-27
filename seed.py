from faker import Faker
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app import models
from datetime import date, timedelta
import random
from decimal import Decimal # Asegúrate de importar Decimal

# Crear tablas si no existen
Base.metadata.create_all(bind=engine)

fake = Faker()

db: Session = SessionLocal()

try:
    # --- Crear Autores ---
    print("Creando autores...")
    authors = []
    for _ in range(5):
        author = models.Author(
            first_name=fake.first_name(),
            last_name=fake.last_name(),
            birth_date=fake.date_of_birth(minimum_age=25, maximum_age=90),
            nationality=fake.country(),
            biography=fake.paragraph(nb_sentences=3)
        )
        authors.append(author)
    db.add_all(authors)
    db.commit()
    # Refrescar autores para obtener IDs asignados por la BD
    for author in authors:
        db.refresh(author)
    print(f"{len(authors)} autores creados.")

    # --- Crear Categorías ---
    print("Creando categorías...")
    categories_data = ["Ficción", "No Ficción", "Ciencia Ficción", "Misterio", "Biografía",
                       "Historia", "Poesía", "Infantil", "Autoayuda", "Cocina"]
    categories = []
    for name in categories_data:
        category = models.Category(name=name, description=fake.sentence())
        categories.append(category)
    db.add_all(categories)
    db.commit()
    # Refrescar categorías para obtener IDs
    for category in categories:
        db.refresh(category)
    print(f"{len(categories)} categorías creadas.")

    # Obtener IDs para relaciones
    author_ids = [a.author_id for a in authors]
    category_ids = [c.category_id for c in categories]

    # --- Crear Libros ---
    print("Creando libros...")
    books = []
    for i in range(20):
        total = random.randint(1, 10)
        
        # --- MODIFICACIÓN AQUÍ ---
        raw_isbn = fake.isbn13()
        clean_isbn = raw_isbn.replace("-", "") # Quitar guiones
        # Asegurarse de que no exceda los 13 caracteres (por si acaso)
        clean_isbn = clean_isbn[:13] 
        # --- FIN MODIFICACIÓN ---

        book = models.Book(
            isbn=clean_isbn, # Usar ISBN limpio
            title=fake.catch_phrase(),
            author_id=random.choice(author_ids),
            category_id=random.choice(category_ids),
            publication_year=random.randint(1950, 2024),
            publisher=fake.company(),
            total_copies=total,
            available_copies=random.randint(0, total),
            pages=random.randint(100, 1000),
            language=random.choice(['Español', 'Inglés'])
        )
        books.append(book)
    db.add_all(books)
    db.commit()
    # Refrescar libros para obtener IDs
    for book in books:
        db.refresh(book)
    print(f"{len(books)} libros creados.")

    # --- Crear Miembros ---
    print("Creando miembros...")
    members = []
    for _ in range(10):
        member = models.Member(
            email=fake.unique.email(),
            first_name=fake.first_name(),
            last_name=fake.last_name(),
            phone=fake.phone_number(),
            address=fake.address(),
            membership_date=fake.date_between(start_date='-2y', end_date='today'),
            membership_status=random.choice(['active', 'active', 'active', 'suspended', 'expired']),
            birth_date=fake.date_of_birth(minimum_age=16, maximum_age=80)
        )
        members.append(member)
    db.add_all(members)
    db.commit()
    # Refrescar miembros para obtener IDs
    for member in members:
        db.refresh(member)
    print(f"{len(members)} miembros creados.")

    # Obtener IDs para préstamos
    # Asegurarse de que solo se usen libros existentes y con copias
    available_books = db.query(models.Book).filter(models.Book.available_copies > 0).all()
    book_ids = [b.book_id for b in available_books]
    active_member_ids = [m.member_id for m in members if m.membership_status == 'active']

    # --- Crear Préstamos ---
    print("Creando préstamos...")
    loans = []
    if book_ids and active_member_ids:
        for _ in range(15):
            loan_date = fake.date_time_between(start_date='-1y', end_date='now')
            due_date_calc = (loan_date + timedelta(days=15)).date()
            status = random.choice(['active', 'returned', 'overdue'])
            return_date = None
            fine = Decimal("0.00") # Usar Decimal para el dinero
            
            chosen_book_id = random.choice(book_ids)
            
            # Ajustar fechas y estado para coherencia
            if status == 'returned':
                return_date = fake.date_time_between(start_date=loan_date, end_date='now')
                if return_date.date() > due_date_calc:
                     days_late = (return_date.date() - due_date_calc).days
                     fine = Decimal(days_late * 10.00) # Asumiendo multa de 10 por día
            elif status == 'overdue':
                 due_date_calc = fake.date_between(start_date='-6m', end_date='-1d') 
                 loan_date = due_date_calc - timedelta(days=random.randint(10, 30))
                 return_date = None
                 days_late = (date.today() - due_date_calc).days
                 fine = Decimal(days_late * 10.00)
            elif status == 'active':
                 due_date_calc = fake.date_between(start_date='today', end_date='+1m')
                 loan_date = due_date_calc - timedelta(days=random.randint(5, 15))
                 return_date = None

            loan = models.Loan(
                book_id=chosen_book_id,
                member_id=random.choice(active_member_ids),
                loan_date=loan_date,
                due_date=due_date_calc,
                return_date=return_date,
                status=status,
                fine_amount=fine
            )
            
            # Decrementar copia del libro si el préstamo no está devuelto
            if status != 'returned':
                book_to_update = db.get(models.Book, chosen_book_id) # Usar db.get para buscar por PK
                if book_to_update and book_to_update.available_copies > 0:
                     book_to_update.available_copies -= 1
                     db.add(book_to_update) # Añadir el libro modificado a la sesión

            loans.append(loan)
            
            # Remover book_id si ya no tiene copias disponibles para evitar prestarlo de nuevo en este script
            if book_to_update and book_to_update.available_copies == 0:
                 if chosen_book_id in book_ids: book_ids.remove(chosen_book_id)


        db.add_all(loans)
        db.commit() # Guardar préstamos y actualizaciones de libros
        print(f"{len(loans)} préstamos creados.")
    else:
        print("No se pudieron crear préstamos por falta de libros disponibles o miembros activos.")

    print("\n¡Población inicial completada!")

except Exception as e:
    print(f"Error durante la población: {e}")
    db.rollback() # Deshacer cambios si algo falló
finally:
    db.close() # Siempre cerrar la sesión