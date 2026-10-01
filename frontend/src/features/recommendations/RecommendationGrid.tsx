// Results display: three archetype sections fed by the useScout mutation.
// Search spans all leagues — cards show league/country for context.

import type { PlayerCard as PlayerCardType, ScoutResponse } from '@/types/scout';

function PlayerCard({ player }: { player: PlayerCardType }) {
  return (
    <div className="player-card">
      <div className="player-card__name">{player.name}</div>
      <div className="player-card__meta">
        {player.club} · {player.league}, {player.country}
      </div>
      <div className="player-card__meta">
        {player.position} · age {player.age}
      </div>
      <div className="player-card__score">
        {(player.synergyScore * 100).toFixed(0)}% fit
      </div>
    </div>
  );
}

function Section({ title, players }: { title: string; players: PlayerCardType[] }) {
  if (players.length === 0) return null;
  return (
    <section className="archetype">
      <h3>{title}</h3>
      <div className="archetype__cards">
        {players.map((p) => (
          <PlayerCard key={p.playerId} player={p} />
        ))}
      </div>
    </section>
  );
}

export default function RecommendationGrid({
  data,
}: {
  data: ScoutResponse;
}) {
  return (
    <div className="recommendations">
      <Section title="Immediate Starter" players={data.immediateStarter} />
      <Section title="Moneyball Arbitrage" players={data.moneyballArbitrage} />
      <Section title="Developmental Upside" players={data.developmentalUpside} />
      {data.immediateStarter.length === 0 &&
        data.moneyballArbitrage.length === 0 &&
        data.developmentalUpside.length === 0 && (
          <p>No players matched those constraints.</p>
        )}
    </div>
  );
}
