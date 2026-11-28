from service.database import Base, engine
from service import model  # noqa: F401 - registers models with Base.metadata

print("Creating tables...")
Base.metadata.create_all(bind=engine)
print("Done!")