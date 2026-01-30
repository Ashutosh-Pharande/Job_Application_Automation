from app.database import SessionLocal
from app.models import User

def create_dummy_user():
    db = SessionLocal()
    
    try:
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == "test@example.com").first()
        
        if existing_user:
            print("✅ Dummy user already exists!")
            print(f"   Email: {existing_user.email}")
            print(f"   ID: {existing_user.id}")
            return
        
        # Create dummy user with simple hashed password
        user = User(
            email="test@example.com",
            hashed_password="dummy_hashed_password_not_used",
            full_name="Test User",
            is_active=True
        )
        
        db.add(user)
        db.commit()
        db.refresh(user)
        
        print("✅ Dummy user created successfully!")
        print(f"   Email: {user.email}")
        print(f"   ID: {user.id}")
        
    except Exception as e:
        print(f"❌ Error creating dummy user: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_dummy_user()