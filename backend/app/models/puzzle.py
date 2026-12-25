import json
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Puzzle(Base):
    __tablename__ = "puzzles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    title = Column(String(255), nullable=False)
    difficulty = Column(String(20), default="medium")
    grid_data = Column(Text, nullable=False)  # JSON serialized grid (list of lists)
    grid_rows = Column(Integer, nullable=False)
    grid_columns = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="puzzles")
    words = relationship("Word", back_populates="puzzle", cascade="all, delete-orphan")
    attempts = relationship("PuzzleAttempt", back_populates="puzzle", cascade="all, delete-orphan")
    hints = relationship("Hint", back_populates="puzzle", cascade="all, delete-orphan")

    def grid(self):
        return json.loads(self.grid_data)

    def set_grid(self, grid):
        self.grid_data = json.dumps(grid)


class Word(Base):
    __tablename__ = "words"

    id = Column(Integer, primary_key=True, index=True)
    puzzle_id = Column(Integer, ForeignKey("puzzles.id"), nullable=False, index=True)
    answer = Column(String(100), nullable=False)
    clue = Column(Text, nullable=False)
    direction = Column(String(10), nullable=False)  # across / down
    start_row = Column(Integer, nullable=False)
    start_column = Column(Integer, nullable=False)
    word_number = Column(Integer, nullable=False)

    puzzle = relationship("Puzzle", back_populates="words")


class PuzzleAttempt(Base):
    __tablename__ = "puzzle_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    puzzle_id = Column(Integer, ForeignKey("puzzles.id"), nullable=False, index=True)
    completion_status = Column(String(20), default="in_progress")
    completion_time = Column(Float, default=0.0)
    score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="attempts")
    puzzle = relationship("Puzzle", back_populates="attempts")


class Hint(Base):
    __tablename__ = "hints"

    id = Column(Integer, primary_key=True, index=True)
    puzzle_id = Column(Integer, ForeignKey("puzzles.id"), nullable=False, index=True)
    hint_type = Column(String(50), nullable=False)
    hint_data = Column(Text, nullable=True)

    puzzle = relationship("Puzzle", back_populates="hints")