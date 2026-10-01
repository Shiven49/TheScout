// Single-screen scouting flow:
// Country -> League -> Club -> pick a position on the pitch -> budget -> Scout.

import ClubSelector from '@/features/club/ClubSelector';
import PitchPicker from '@/features/tactics/PitchPicker';
import BudgetPanel from '@/features/budget/BudgetPanel';
import RecommendationGrid from '@/features/recommendations/RecommendationGrid';
import { useClubs, useScout } from '@/hooks/useScout';
import { useScoutStore } from '@/store/scoutStore';

export default function ScoutPage() {
  const { data: clubs, isLoading, isError } = useClubs();
  const scout = useScout();
  const { club, positionCode } = useScoutStore();

  const canScout = Boolean(club && positionCode) && !scout.isPending;

  if (isLoading) return <p>Loading clubs...</p>;
  if (isError) return <p>Could not load clubs. Is the backend running?</p>;

  return (
    <div className="scout-page">
      <header>
        <h1>The Scout</h1>
        <p>Tactical fit meets financial reality.</p>
      </header>

      <div className="scout-controls">
        <ClubSelector clubs={clubs ?? []} />
        <PitchPicker />
      </div>

      <BudgetPanel />

      <button
        className="scout-button"
        disabled={!canScout}
        onClick={() => scout.mutate()}
      >
        {scout.isPending ? 'Scouting...' : 'Run Scout'}
      </button>

      {scout.isError && (
        <p className="error">
          {scout.error.message.includes('422')
            ? 'Those constraints violate financial rules — raise the budget or wage cap.'
            : 'Scouting failed. Check the backend and ML service are running.'}
        </p>
      )}

      {scout.data && <RecommendationGrid data={scout.data} />}
    </div>
  );
}
