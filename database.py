

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-c75bf5a9a1e64a9b853dbdf3bc9990d6-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzgxMzM2MDIsInAiOnsicm9hIjp7Im5zIjpbIjAxOWUwMTA1LTg2MDEtNzc3OC05YWU4LTY3YTVhMGVlYjE5NCJdfSwicnciOnsibnMiOlsiMDE5ZTAxMDUtODYwMS03Nzc4LTlhZTgtNjdhNWEwZWViMTk0Il19fSwicmlkIjoiMmViN2U1OTItYzk1MS00NDNlLThmMWItYjhjYTA1N2Y0NjYxIn0.wECVqWtqAH7aodP4YRKv6nv2ZMUsxMCTnsqG9PiugkS8bnrEFwuK5KhTtrUhfFaJv-osoEv4EZju9i35oOBhAw",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

