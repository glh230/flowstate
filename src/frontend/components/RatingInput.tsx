"use client";
interface Props {
  label: string;
  value: number;
  onChange: (v: number) => void;
  emojis: string[];
}

export default function RatingInput({ label, value, onChange, emojis }: Props) {
  return (
    <div>
      <label className="block text-sm text-gray-400 mb-2">{label}</label>
      <div className="flex gap-2">
        {emojis.map((emoji, i) => (
          <button
            key={i}
            type="button"
            onClick={() => onChange(i + 1)}
            className={`text-2xl p-1 rounded-lg transition-all ${
              value === i + 1
                ? "bg-brand-600 scale-110"
                : "opacity-50 hover:opacity-80 hover:scale-105"
            }`}
            title={`${i + 1}/5`}
          >
            {emoji}
          </button>
        ))}
      </div>
    </div>
  );
}
