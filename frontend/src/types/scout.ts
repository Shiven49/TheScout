// Shared types mirroring backend DTOs and SCHEMA.md.
// Tactics are never sent by the client — they are inherited from the club row.

export interface Club {
  id: number;
  name: string;
  managerName: string | null;
  country: string;
  league: string;
  division: number;
  formation: string | null;
}

export interface ClubConstraints {
  transferBudgetLimit: number;
  wageCapLimitAnnual: number;
  maxAgePolicy: number;
  nonEuSlotsAvailable: number;
}

export interface ScoutRequest {
  clubId: number;
  positionCode: string;
  constraints: ClubConstraints;
}

export interface PlayerCard {
  playerId: number;
  name: string;
  club: string;
  league: string;
  country: string;
  position: string;
  age: number;
  synergyScore: number;
}

export interface ScoutResponse {
  immediateStarter: PlayerCard[];
  moneyballArbitrage: PlayerCard[];
  developmentalUpside: PlayerCard[];
}
