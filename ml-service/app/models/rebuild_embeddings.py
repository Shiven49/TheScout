"""Batch job: recompute every player's embedding column.

Run after data loads or model retraining:
    python -m app.models.rebuild_embeddings

Uses the trained Two-Tower player tower when weights exist, otherwise the
deterministic baseline projection (same code path as inference, so results
are consistent either way).
"""

from sqlalchemy import create_engine, text

from app.core.config import settings
from app.schemas.attributes import player_attrs_to_vector
from app.services.embedding_service import embed_player_attributes


def main() -> None:
    engine = create_engine(settings.database_url)
    with engine.begin() as conn:
        rows = conn.execute(text("SELECT id, attributes FROM players")).mappings().all()
        for row in rows:
            vector = player_attrs_to_vector(row["attributes"] or {})
            embedding = embed_player_attributes(vector)
            conn.execute(
                text("UPDATE players SET embedding = :e::vector WHERE id = :id"),
                {"e": "[" + ",".join(str(x) for x in embedding) + "]", "id": row["id"]},
            )
        print(f"Rebuilt embeddings for {len(rows)} players.")


if __name__ == "__main__":
    main()
