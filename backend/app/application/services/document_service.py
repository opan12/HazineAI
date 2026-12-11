from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

import pandas as pd


@dataclass(frozen=True)
class Document:
    """A single source document prepared for the RAG pipeline."""

    document_id: str
    content: str
    metadata: dict[str, str | int]


class DocumentService:
    """Loads tabular source files without coupling them to the database layer."""

    def load_csv(
        self,
        file_path: str | Path,
        *,
        encoding: str = "utf-8-sig",
    ) -> list[Document]:
        path = Path(file_path)
        if not path.is_file():
            raise FileNotFoundError(f"CSV dosyası bulunamadı: {path}")
        if path.suffix.lower() != ".csv":
            raise ValueError(f"Yalnızca CSV dosyaları desteklenir: {path}")

        frame = pd.read_csv(
            path,
            dtype=str,
            keep_default_na=False,
            encoding=encoding,
        )
        frame.columns = [str(column).strip() for column in frame.columns]
        if frame.empty:
            return []
        if any(not column for column in frame.columns):
            raise ValueError("CSV başlıkları boş olamaz.")

        documents: list[Document] = []
        source = path.as_posix()
        for row_number, row in enumerate(frame.to_dict(orient="records"), start=2):
            fields = [
                f"{column}: {str(value).strip()}"
                for column, value in row.items()
                if str(value).strip()
            ]
            content = "\n".join(fields)
            if not content:
                continue

            transaction_id = str(row.get("Transaction ID", "")).strip()
            stable_identity = transaction_id or str(row_number)
            digest = hashlib.sha256(
                f"{stable_identity}:{content}".encode("utf-8")
            ).hexdigest()[:16]
            documents.append(
                Document(
                    document_id=f"{path.stem}-{stable_identity}-{digest}",
                    content=content,
                    metadata={
                        "source": source,
                        "file_name": path.name,
                        "row_number": row_number,
                        "transaction_id": transaction_id,
                        "date": str(row.get("Date", "")),
                        "month": str(row.get("Month", "")),
                        "quarter": str(row.get("Quarter", "")),
                        "department": str(row.get("Department", "")),
                        "category": str(row.get("Category", "")),
                        "subcategory": str(row.get("Subcategory", "")),
                        "transaction_type": str(row.get("Transaction Type", "")),
                        "cash_inflow": str(row.get("Cash Inflow", "0")),
                        "cash_outflow": str(row.get("Cash Outflow", "0")),
                    },
                )
            )
        return documents
