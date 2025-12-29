import json
from sqlalchemy import create_engine, Column, Integer, String, Float, Text, Boolean
from sqlalchemy.orm import sessionmaker, declarative_base

# 1. Setup Database Connection (SQLite)
DATABASE_URL = "sqlite:///mba_resumes.db"
engine = create_engine(DATABASE_URL)

# 2. Define the Base Class
Base = declarative_base()


# 3. Define the Table Schema (Model)
# NOTE: Complex lists (education, experience, skills) are stored as JSON strings (Text)
class ResumeRecord(Base):
    __tablename__ = 'resumes'

    id = Column(Integer, primary_key=True, index=True)

    # Core Identification Fields
    name = Column(String, index=True)
    roll_no = Column(String, unique=True, index=True)
    email = Column(String)

    # Matching Fields (Directly usable)
    program = Column(String)
    leadership = Column(Boolean)
    reputation = Column(Float)

    # Extracted Lists (Stored as JSON Text)
    skills = Column(Text)
    education_json = Column(Text)
    experience_json = Column(Text)
    certifications = Column(Text)
    achievements = Column(Text)
    interests = Column(Text)


# 4. Create the table in the database file
def init_db():
    Base.metadata.create_all(bind=engine)


# 5. Define the Session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# 6. Saving Function
def save_resume_data(data: dict):
    """Takes the dictionary output from the extractor and saves it to the database."""
    db = SessionLocal()
    try:
        # 1. Prepare data for database storage (serialize complex fields)
        new_record = ResumeRecord(
            name=data.get('name'),
            roll_no=data.get('roll_no'),
            email=data.get('email'),
            program=data.get('program'),
            leadership=data.get('leadership', False),
            reputation=data.get('reputation', 0.0),

            # Serialize the list/dict fields into JSON strings
            skills=json.dumps(data.get('skills', [])),
            education_json=json.dumps(data.get('education', [])),
            experience_json=json.dumps(data.get('experience', [])),
            certifications=json.dumps(data.get('certifications', [])),
            achievements=json.dumps(data.get('achievements', [])),
            interests=json.dumps(data.get('interests', []))
        )

        # 2. Add and commit to the database
        db.add(new_record)
        db.commit()
        db.refresh(new_record)
        print(f"💾 Successfully saved data for {new_record.name} (ID: {new_record.id}).")

    except Exception as e:
        db.rollback()
        # You would typically handle IntegrityError (e.g., duplicate roll_no) here
        print(f"❌ Error saving data: {e}")

    finally:
        db.close()


# In db_service.py, add this function below save_resume_data

from sqlalchemy import select


def get_all_resumes():
    """
    Retrieves all resume records from the database.
    De-serializes the JSON strings back into dictionaries/lists.
    """
    db = SessionLocal()
    records = []
    try:
        # Use SQLAlchemy's select statement to fetch all records
        stmt = select(ResumeRecord)
        results = db.execute(stmt).scalars().all()

        for record in results:
            # Reconstruct the original dictionary structure
            resume_dict = {
                'name': record.name,
                'roll_no': record.roll_no,
                'email': record.email,
                'program': record.program,
                'leadership': record.leadership,
                'reputation': record.reputation,

                # Deserialize the JSON strings back into lists/dictionaries
                'skills': json.loads(record.skills),
                'education': json.loads(record.education_json),
                'experience': json.loads(record.experience_json),
                'certifications': json.loads(record.certifications),
                'achievements': json.loads(record.achievements),
                'interests': json.loads(record.interests)
            }
            records.append(resume_dict)

        return records

    except Exception as e:
        print(f"❌ Error retrieving data: {e}")
        return []

    finally:
        db.close()
# Initialize the database when this module is imported
init_db()