// Zustand store for the scouting selection state.
// Chosen over Context to avoid re-render storms — see ARCHITECTURE.md §2.1.

import { create } from 'zustand';
import type { Club, ClubConstraints } from '@/types/scout';

interface ScoutState {
  // cascade state — each level resets what follows it
  country: string | null;
  league: string | null;
  club: Club | null;
  positionCode: string | null;
  constraints: ClubConstraints;
  selectCountry: (country: string) => void;
  selectLeague: (league: string) => void;
  selectClub: (club: Club) => void;
  selectPosition: (code: string) => void;
  setConstraints: (constraints: Partial<ClubConstraints>) => void;
}

export const useScoutStore = create<ScoutState>((set) => ({
  country: null,
  league: null,
  club: null,
  positionCode: null,
  constraints: {
    transferBudgetLimit: 40_000_000,
    wageCapLimitAnnual: 5_000_000,
    maxAgePolicy: 30,
    nonEuSlotsAvailable: 0,
  },
  selectCountry: (country) =>
    set({ country, league: null, club: null, positionCode: null }),
  selectLeague: (league) =>
    set({ league, club: null, positionCode: null }),
  selectClub: (club) =>
    set({ club, positionCode: null }),
  selectPosition: (positionCode) => set({ positionCode }),
  setConstraints: (constraints) =>
    set((s) => ({ constraints: { ...s.constraints, ...constraints } })),
}));
