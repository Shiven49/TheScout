// Financial constraint inputs. Budget is the hero control (slider);
// the rest are secondary numeric inputs matching ClubConstraints.

import { useScoutStore } from '@/store/scoutStore';
import Slider from '@/components/common/Slider';
import { formatEur } from '@/utils/format';

const MAX_BUDGET = 200_000_000;
const STEP = 1_000_000;

export default function BudgetPanel() {
  const { constraints, setConstraints } = useScoutStore();

  return (
    <div className="budget-panel">
      <Slider
        label={`Transfer budget — ${formatEur(constraints.transferBudgetLimit)}`}
        value={constraints.transferBudgetLimit / MAX_BUDGET}
        onChange={(v) =>
          setConstraints({ transferBudgetLimit: Math.round(v * MAX_BUDGET / STEP) * STEP })
        }
      />
      <div className="budget-secondary">
        <label>
          Wage cap (annual)
          <input
            type="number"
            value={constraints.wageCapLimitAnnual}
            step={500_000}
            min={0}
            onChange={(e) =>
              setConstraints({ wageCapLimitAnnual: Number(e.target.value) })
            }
          />
        </label>
        <label>
          Max age
          <input
            type="number"
            value={constraints.maxAgePolicy}
            min={16}
            max={45}
            onChange={(e) =>
              setConstraints({ maxAgePolicy: Number(e.target.value) })
            }
          />
        </label>
        <label>
          Non-EU slots
          <input
            type="number"
            value={constraints.nonEuSlotsAvailable}
            min={0}
            max={10}
            onChange={(e) =>
              setConstraints({ nonEuSlotsAvailable: Number(e.target.value) })
            }
          />
        </label>
      </div>
    </div>
  );
}
