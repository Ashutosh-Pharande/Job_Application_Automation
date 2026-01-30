from app.database import engine, Base
from app.models import User, Resume, Job, Application

# Create all tables
Base.metadata.create_all(bind=engine)

print("✅ All database tables created successfully!")