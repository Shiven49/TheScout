// Clickable SVG pitch showing the selected club's formation.
// The user picks which position to scout by clicking a slot — the slot's
// position_code becomes the search filter. Tactics stay club-owned.

import { useScoutStore } from '@/store/scoutStore';
import { slotsForFormation } from '@/utils/formations';

export default function PitchPicker() {
  const { club, positionCode, selectPosition } = useScoutStore();

  if (!club) {
    return (
      <div className="pitch pitch--empty">
        <p>Select a club to see its formation</p>
      </div>
    );
  }

  const slots = slotsForFormation(club.formation);

  return (
    <div className="pitch-wrap">
      <p className="pitch-caption">
        {club.name} · {club.formation ?? '4-3-3'}
        {club.managerName ? ` · ${club.managerName}` : ''}
      </p>
      <svg viewBox="0 0 100 110" className="pitch">
        {/* pitch outline + halfway line + boxes */}
        <rect x="2" y="2" width="96" height="106" className="pitch-line" />
        <line x1="2" y1="55" x2="98" y2="55" className="pitch-line" />
        <rect x="30" y="2" width="40" height="14" className="pitch-line" />
        <rect x="30" y="94" width="40" height="14" className="pitch-line" />
        <circle cx="50" cy="55" r="8" className="pitch-line" />
        {slots.map((slot, i) => (
          <g
            key={`${slot.code}-${i}`}
            className={
              'pitch-slot' +
              (positionCode === slot.code ? ' pitch-slot--selected' : '')
            }
            onClick={() => selectPosition(slot.code)}
          >
            <circle cx={slot.x} cy={slot.y} r="5" />
            <text x={slot.x} y={slot.y + 0.8} textAnchor="middle">
              {slot.label}
            </text>
          </g>
        ))}
      </svg>
      {positionCode && (
        <p className="pitch-selected">Scouting: {positionCode}</p>
      )}
    </div>
  );
}
