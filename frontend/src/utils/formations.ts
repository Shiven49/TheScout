// Formation -> pitch slot map. Coordinates are percentages (x = width,
// y = height with 0 at the top/attack end) for the SVG pitch picker.
// Slot codes match players.position_code (SCHEMA.md).

export interface PitchSlot {
  code: string;   // position_code
  label: string;  // display
  x: number;      // 0-100
  y: number;      // 0-100
}

const FORMATIONS: Record<string, PitchSlot[]> = {
  '4-3-3': [
    { code: 'GK', label: 'GK', x: 50, y: 92 },
    { code: 'LB', label: 'LB', x: 15, y: 72 }, { code: 'CB', label: 'CB', x: 38, y: 76 },
    { code: 'CB', label: 'CB', x: 62, y: 76 }, { code: 'RB', label: 'RB', x: 85, y: 72 },
    { code: 'CM', label: 'CM', x: 25, y: 48 }, { code: 'DM', label: 'DM', x: 50, y: 55 },
    { code: 'CM', label: 'CM', x: 75, y: 48 },
    { code: 'LW', label: 'LW', x: 15, y: 22 }, { code: 'ST', label: 'ST', x: 50, y: 15 },
    { code: 'RW', label: 'RW', x: 85, y: 22 },
  ],
  '4-4-2': [
    { code: 'GK', label: 'GK', x: 50, y: 92 },
    { code: 'LB', label: 'LB', x: 15, y: 72 }, { code: 'CB', label: 'CB', x: 38, y: 76 },
    { code: 'CB', label: 'CB', x: 62, y: 76 }, { code: 'RB', label: 'RB', x: 85, y: 72 },
    { code: 'LM', label: 'LM', x: 15, y: 45 }, { code: 'CM', label: 'CM', x: 38, y: 50 },
    { code: 'CM', label: 'CM', x: 62, y: 50 }, { code: 'RM', label: 'RM', x: 85, y: 45 },
    { code: 'ST', label: 'ST', x: 38, y: 18 }, { code: 'ST', label: 'ST', x: 62, y: 18 },
  ],
  '4-2-3-1': [
    { code: 'GK', label: 'GK', x: 50, y: 92 },
    { code: 'LB', label: 'LB', x: 15, y: 72 }, { code: 'CB', label: 'CB', x: 38, y: 76 },
    { code: 'CB', label: 'CB', x: 62, y: 76 }, { code: 'RB', label: 'RB', x: 85, y: 72 },
    { code: 'DM', label: 'DM', x: 38, y: 56 }, { code: 'DM', label: 'DM', x: 62, y: 56 },
    { code: 'LW', label: 'LW', x: 18, y: 32 }, { code: 'AM', label: 'AM', x: 50, y: 32 },
    { code: 'RW', label: 'RW', x: 82, y: 32 },
    { code: 'ST', label: 'ST', x: 50, y: 14 },
  ],
  '3-5-2': [
    { code: 'GK', label: 'GK', x: 50, y: 92 },
    { code: 'CB', label: 'CB', x: 25, y: 74 }, { code: 'CB', label: 'CB', x: 50, y: 78 },
    { code: 'CB', label: 'CB', x: 75, y: 74 },
    { code: 'LWB', label: 'LWB', x: 10, y: 48 }, { code: 'CM', label: 'CM', x: 32, y: 52 },
    { code: 'DM', label: 'DM', x: 50, y: 58 }, { code: 'CM', label: 'CM', x: 68, y: 52 },
    { code: 'RWB', label: 'RWB', x: 90, y: 48 },
    { code: 'ST', label: 'ST', x: 38, y: 18 }, { code: 'ST', label: 'ST', x: 62, y: 18 },
  ],
  '3-4-3': [
    { code: 'GK', label: 'GK', x: 50, y: 92 },
    { code: 'CB', label: 'CB', x: 25, y: 74 }, { code: 'CB', label: 'CB', x: 50, y: 78 },
    { code: 'CB', label: 'CB', x: 75, y: 74 },
    { code: 'LM', label: 'LM', x: 15, y: 48 }, { code: 'CM', label: 'CM', x: 40, y: 52 },
    { code: 'CM', label: 'CM', x: 60, y: 52 }, { code: 'RM', label: 'RM', x: 85, y: 48 },
    { code: 'LW', label: 'LW', x: 20, y: 20 }, { code: 'ST', label: 'ST', x: 50, y: 14 },
    { code: 'RW', label: 'RW', x: 80, y: 20 },
  ],
  '5-3-2': [
    { code: 'GK', label: 'GK', x: 50, y: 92 },
    { code: 'LWB', label: 'LWB', x: 8, y: 68 }, { code: 'CB', label: 'CB', x: 28, y: 76 },
    { code: 'CB', label: 'CB', x: 50, y: 80 }, { code: 'CB', label: 'CB', x: 72, y: 76 },
    { code: 'RWB', label: 'RWB', x: 92, y: 68 },
    { code: 'CM', label: 'CM', x: 30, y: 46 }, { code: 'DM', label: 'DM', x: 50, y: 52 },
    { code: 'CM', label: 'CM', x: 70, y: 46 },
    { code: 'ST', label: 'ST', x: 40, y: 18 }, { code: 'ST', label: 'ST', x: 60, y: 18 },
  ],
  '4-1-4-1': [
    { code: 'GK', label: 'GK', x: 50, y: 92 },
    { code: 'LB', label: 'LB', x: 15, y: 72 }, { code: 'CB', label: 'CB', x: 38, y: 76 },
    { code: 'CB', label: 'CB', x: 62, y: 76 }, { code: 'RB', label: 'RB', x: 85, y: 72 },
    { code: 'DM', label: 'DM', x: 50, y: 60 },
    { code: 'LM', label: 'LM', x: 15, y: 40 }, { code: 'CM', label: 'CM', x: 38, y: 42 },
    { code: 'CM', label: 'CM', x: 62, y: 42 }, { code: 'RM', label: 'RM', x: 85, y: 40 },
    { code: 'ST', label: 'ST', x: 50, y: 15 },
  ],
};

export function slotsForFormation(formation: string | null): PitchSlot[] {
  return FORMATIONS[formation ?? '4-3-3'] ?? FORMATIONS['4-3-3'];
}
