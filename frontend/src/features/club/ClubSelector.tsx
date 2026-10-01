// Cascading Country -> League -> Club selectors.
// Clubs arrive as a flat list; we derive each level's options from it.
// Picking a level resets everything below it (handled in the store).

import type { Club } from '@/types/scout';
import { useScoutStore } from '@/store/scoutStore';

interface Props {
  clubs: Club[];
}

export default function ClubSelector({ clubs }: Props) {
  const { country, league, club, selectCountry, selectLeague, selectClub } =
    useScoutStore();

  const countries = [...new Set(clubs.map((c) => c.country))].sort();
  const leagues = [
    ...new Set(clubs.filter((c) => c.country === country).map((c) => c.league)),
  ].sort();
  const leagueClubs = clubs.filter(
    (c) => c.country === country && c.league === league,
  );

  return (
    <div className="club-selector">
      <select
        value={country ?? ''}
        onChange={(e) => selectCountry(e.target.value)}
      >
        <option value="" disabled>
          Country
        </option>
        {countries.map((c) => (
          <option key={c} value={c}>
            {c}
          </option>
        ))}
      </select>

      <select
        value={league ?? ''}
        disabled={!country}
        onChange={(e) => selectLeague(e.target.value)}
      >
        <option value="" disabled>
          League
        </option>
        {leagues.map((l) => (
          <option key={l} value={l}>
            {l}
          </option>
        ))}
      </select>

      <select
        value={club?.id ?? ''}
        disabled={!league}
        onChange={(e) => {
          const picked = leagueClubs.find((c) => c.id === Number(e.target.value));
          if (picked) selectClub(picked);
        }}
      >
        <option value="" disabled>
          Club
        </option>
        {leagueClubs.map((c) => (
          <option key={c.id} value={c.id}>
            {c.name}
            {c.managerName ? ` — ${c.managerName}` : ''}
          </option>
        ))}
      </select>
    </div>
  );
}
