from sqlalchemy import Column, Integer, String, Date, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()

class ContentRank(Base):
    __tablename__ = 'content_rank'

    id = Column(Integer, primary_key=True)
    title_id = Column(String, index=True)
    observation_date = Column(Date, index=True)
    rank = Column(Integer)
    region = Column(String, index=True)
    title_name = Column(String)
    type = Column(String) # Show or Movie
    days_since_release = Column(Integer)

def init_db(db_url="sqlite:///engine.db"):
    engine = create_engine(db_url)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return engine, SessionLocal
