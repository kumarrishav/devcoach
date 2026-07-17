import uuid
from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import Boolean, ForeignKey, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Player(Base):
    __tablename__ = "players"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    external_id: Mapped[str | None] = mapped_column(Text)  # Zero.xyz identity id
    display_name: Mapped[str] = mapped_column(Text, nullable=False, server_default="Demo Player")
    created_at: Mapped[datetime] = mapped_column(server_default=text("now()"))


class GameSession(Base):
    """Maps to the `sessions` table. Named GameSession in Python to avoid
    colliding with sqlalchemy.orm.Session."""

    __tablename__ = "sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    player_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"), nullable=False)
    game_id: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default="active")
    course_name: Mapped[str | None] = mapped_column(Text)
    context: Mapped[dict | None] = mapped_column(JSONB)
    started_at: Mapped[datetime] = mapped_column(server_default=text("now()"))
    stopped_at: Mapped[datetime | None] = mapped_column()

    events: Mapped[list["Event"]] = relationship(back_populates="session", order_by="Event.created_at")
    analysis: Mapped["Analysis | None"] = relationship(back_populates="session", uselist=False)


class Event(Base):
    __tablename__ = "events"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    session_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("sessions.id"), nullable=False)
    text_: Mapped[str] = mapped_column("text", Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(server_default=text("now()"))

    session: Mapped["GameSession"] = relationship(back_populates="events")


class Analysis(Base):
    __tablename__ = "analyses"
    __table_args__ = (UniqueConstraint("session_id"),)

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    session_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("sessions.id"), nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default="pending")
    diagnosis: Mapped[dict | None] = mapped_column(JSONB)
    good_moments: Mapped[list | None] = mapped_column(JSONB)
    bad_moments: Mapped[list | None] = mapped_column(JSONB)
    progress_vs_prior_plan: Mapped[str | None] = mapped_column(Text)
    focus_areas: Mapped[list | None] = mapped_column(JSONB)
    retrieval_used: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false")
    web_search_used: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false")
    error_message: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(server_default=text("now()"))
    completed_at: Mapped[datetime | None] = mapped_column()

    session: Mapped["GameSession"] = relationship(back_populates="analysis")
    drills: Mapped[list["Drill"]] = relationship(back_populates="analysis")


class Drill(Base):
    __tablename__ = "drills"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    analysis_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("analyses.id"), nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    analysis: Mapped["Analysis"] = relationship(back_populates="drills")


class GameEmbedding(Base):
    __tablename__ = "game_embeddings"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    game_id: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    embedding = mapped_column(Vector(4096), nullable=False)  # Nebius Qwen3-Embedding-8B dim
    meta: Mapped[dict | None] = mapped_column("metadata", JSONB)
    created_at: Mapped[datetime] = mapped_column(server_default=text("now()"))


class PlayerMemory(Base):
    """Last-resort fallback for durable coaching-plan memory, used only if
    Zero.xyz is unavailable/unconfigured (see services/memory_service.py).
    Not the primary store — Zero.xyz is the required sponsor integration for
    identity/long-term memory."""

    __tablename__ = "player_memory"
    __table_args__ = (UniqueConstraint("player_id", "game_id"),)

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    player_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"), nullable=False)
    game_id: Mapped[str] = mapped_column(Text, nullable=False)
    plan: Mapped[dict] = mapped_column(JSONB, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(server_default=text("now()"), onupdate=text("now()"))
