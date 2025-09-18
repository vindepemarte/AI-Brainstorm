from app.db.database import engine, Base
from app.db.models import Team, Agent, Conversation, Message


async def init_db():
    """Initialize the database and create all tables."""
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # You can add initial data seeding here if needed
    print("Database initialized successfully")