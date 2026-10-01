"""Two-Tower training script.

Usage:
    python -m app.models.train --data path/to/labels.csv --epochs 20

Input format (SCHEMA.md §5): columns club_id, player_id, fit_label.
Club tower inputs come from the `clubs` table; player attributes from
`players.attributes` — labels stay lightweight.

Loss: binary cross-entropy on cosine similarity — the simplest correct signal
for 'did this player fit this club'. Swap for InfoNCE/triplet loss later if
the data team provides richer labels.
"""

import argparse

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sqlalchemy import create_engine, text

from app.core.config import settings
from app.models.two_tower import TwoTowerModel, club_index, geo_index
from app.schemas.attributes import club_tactics_to_vector, player_attrs_to_vector


def load_dataset(csv_path: str):
    """Returns tensors for both towers + labels, or None if data is missing."""
    df = pd.read_csv(csv_path)
    engine = create_engine(settings.database_url)
    with engine.connect() as conn:
        players = conn.execute(text("SELECT id, attributes FROM players")).mappings().all()
        clubs = conn.execute(
            text("SELECT id, tactics, country, league, division FROM clubs")
        ).mappings().all()

    attrs_by_id = {r["id"]: r["attributes"] for r in players}
    club_by_id = {r["id"]: r for r in clubs}

    tactics, club_ids, countries, leagues, divisions = [], [], [], [], []
    player_vecs, labels = [], []
    for row in df.itertuples():
        club, attrs = club_by_id.get(row.club_id), attrs_by_id.get(row.player_id)
        if club is None or attrs is None:
            continue  # label references an entity we don't have — skip
        tactics.append(club_tactics_to_vector(club["tactics"] or {}))
        club_ids.append(club_index(club["id"]))
        countries.append(geo_index(club["country"]))
        leagues.append(geo_index(club["league"]))
        divisions.append(float(club["division"]))
        player_vecs.append(player_attrs_to_vector(attrs))
        labels.append(float(row.fit_label))

    f32 = torch.float32
    return (
        torch.tensor(np.array(tactics), dtype=f32),
        torch.tensor(club_ids),
        torch.tensor(countries),
        torch.tensor(leagues),
        torch.tensor(np.array(divisions), dtype=f32).unsqueeze(-1),
        torch.tensor(np.array(player_vecs), dtype=f32),
        torch.tensor(labels, dtype=f32),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the Two-Tower scout model")
    parser.add_argument("--data", required=False, help="Path to labeled fit CSV")
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--dry-run", action="store_true", help="Build model, skip training")
    args = parser.parse_args()

    model = TwoTowerModel()
    if args.dry_run or not args.data:
        print("Model built OK. Pass --data to train.")
        return

    tactics, club_ids, countries, leagues, divisions, players, labels = load_dataset(args.data)
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)
    loss_fn = nn.BCEWithLogitsLoss()

    for epoch in range(args.epochs):
        optimizer.zero_grad()
        # cosine similarity scaled into a usable logit range
        logits = (model.encode_club(tactics, club_ids, countries, leagues, divisions)
                  * model.encode_player(players)).sum(-1) * 10
        loss = loss_fn(logits, labels)
        loss.backward()
        optimizer.step()
        print(f"epoch {epoch + 1}/{args.epochs}  loss={loss.item():.4f}")

    torch.save(model.state_dict(), settings.model_weights_path)
    print(f"Weights saved to {settings.model_weights_path}")


if __name__ == "__main__":
    main()
