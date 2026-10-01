// Shared 0-1 slider for continuous tactic/attribute inputs.
// TODO: label + value display + onChange -> useScoutStore.setTactic.

interface SliderProps {
  label: string;
  value: number;
  onChange: (value: number) => void;
}

export default function Slider({ label, value, onChange }: SliderProps) {
  return (
    <label>
      {label}
      <input
        type="range"
        min={0}
        max={1}
        step={0.01}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
      />
    </label>
  );
}
