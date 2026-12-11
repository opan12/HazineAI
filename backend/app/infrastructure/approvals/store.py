from __future__ import annotations

import json
from pathlib import Path

from sqlalchemy import Column, DateTime, MetaData, String, Table, create_engine, delete, insert, select
from sqlalchemy.engine import Engine
from sqlalchemy.sql import func

from backend.app.application.agents.state import AgentRequest


class ApprovalStore:
    """SQLite-backed approval store that survives API restarts."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.engine: Engine = create_engine(
            f"sqlite:///{self.path.as_posix()}",
            connect_args={"check_same_thread": False},
        )
        self.metadata = MetaData()
        self.pending_approvals = Table(
            "pending_approvals",
            self.metadata,
            Column("approval_id", String(128), primary_key=True),
            Column("request_json", String, nullable=False),
            Column(
                "created_at",
                DateTime,
                server_default=func.current_timestamp(),
                nullable=False,
            ),
        )
        self._initialize()

    def _initialize(self) -> None:
        self.metadata.create_all(self.engine)

    def save(self, approval_id: str, request: AgentRequest) -> None:
        statement = insert(self.pending_approvals).values(
            approval_id=approval_id,
            request_json=request.model_dump_json(),
        )
        with self.engine.begin() as connection:
            connection.execute(statement)

    def pop(self, approval_id: str) -> AgentRequest | None:
        query = select(self.pending_approvals.c.request_json).where(
            self.pending_approvals.c.approval_id == approval_id
        )
        remove = delete(self.pending_approvals).where(
            self.pending_approvals.c.approval_id == approval_id
        )
        with self.engine.begin() as connection:
            row = connection.execute(query).first()
            if row is None:
                return None
            connection.execute(remove)
        return AgentRequest.model_validate(json.loads(row.request_json))































































































































class DatabaseApprovalStore:
    """SQLAlchemy-backed approval store for the central SQL Server database."""

    def __init__(
        self,
        engine: Engine,
        *,
        schema: str = "dbo",
        table_name: str = "agent_pending_approvals",
    ) -> None:
        self.engine = engine
        self.metadata = MetaData(schema=schema)
        self.pending_approvals = Table(
            table_name,
            self.metadata,
            Column("approval_id", String(128), primary_key=True),
            Column("request_json", String, nullable=False),
            Column(
                "created_at",
                DateTime,
                server_default=func.current_timestamp(),
                nullable=False,
            ),
        )

    def _initialize(self) -> None:
        self.metadata.create_all(self.engine)

    def save(self, approval_id: str, request: AgentRequest) -> None:
        self._initialize()
        statement = insert(self.pending_approvals).values(
            approval_id=approval_id,
            request_json=request.model_dump_json(),
        )
        with self.engine.begin() as connection:
            connection.execute(statement)

    def pop(self, approval_id: str) -> AgentRequest | None:
        self._initialize()
        query = select(self.pending_approvals.c.request_json).where(
            self.pending_approvals.c.approval_id == approval_id
        )
        remove = delete(self.pending_approvals).where(
            self.pending_approvals.c.approval_id == approval_id
        )
        with self.engine.begin() as connection:
            row = connection.execute(query).first()
            if row is None:
                return None
            connection.execute(remove)
        return AgentRequest.model_validate(json.loads(row.request_json))
