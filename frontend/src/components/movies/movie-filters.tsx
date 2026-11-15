"use client";

import type { ReactNode } from "react";

import type { AgeRating } from "@/@types/movie";
import { AGE_RATINGS } from "@/@types/movie";
import { cn } from "@/utils/cn";

const ratingConfig: Record<
  AgeRating | "ALL",
  { label: string; activeClass: string; inactiveClass: string }
> = {
  ALL: {
    label: "Tất cả độ tuổi",
    activeClass: "bg-cyan-500 text-black border-cyan-400 font-bold shadow-lg shadow-cyan-500/30",
    inactiveClass: "bg-white/5 text-gray-300 border-white/10 hover:border-cyan-500/40 hover:text-white",
  },
  P: {
    label: "P · Mọi lứa tuổi",
    activeClass: "bg-emerald-500 text-black border-emerald-400 font-bold shadow-lg shadow-emerald-500/30",
    inactiveClass: "bg-emerald-500/10 text-emerald-300 border-emerald-500/30 hover:bg-emerald-500/20",
  },
  K: {
    label: "K · Dưới 13 tuổi",
    activeClass: "bg-blue-500 text-white border-blue-400 font-bold shadow-lg shadow-blue-500/30",
    inactiveClass: "bg-blue-500/10 text-blue-300 border-blue-500/30 hover:bg-blue-500/20",
  },
  T13: {
    label: "T13 · Từ 13 tuổi",
    activeClass: "bg-amber-500 text-black border-amber-400 font-bold shadow-lg shadow-amber-500/30",
    inactiveClass: "bg-amber-500/10 text-amber-300 border-amber-500/30 hover:bg-amber-500/20",
  },
  T16: {
    label: "T16 · Từ 16 tuổi",
    activeClass: "bg-orange-500 text-black border-orange-400 font-bold shadow-lg shadow-orange-500/30",
    inactiveClass: "bg-orange-500/10 text-orange-300 border-orange-500/30 hover:bg-orange-500/20",
  },
  T18: {
    label: "T18 · 18+ (CCCD)",
    activeClass: "bg-rose-500 text-white border-rose-400 font-bold shadow-lg shadow-rose-500/30",
    inactiveClass: "bg-rose-500/10 text-rose-300 border-rose-500/30 hover:bg-rose-500/20",
  },
};

function ChipRow({ children }: { children: ReactNode }) {
  return (
    <div className="-mx-1 flex gap-2.5 overflow-x-auto px-1 pb-1 [-ms-overflow-style:none] [scrollbar-width:none] sm:flex-wrap sm:overflow-visible [&::-webkit-scrollbar]:hidden">
      {children}
    </div>
  );
}

function Chip({
  active,
  label,
  onClick,
  activeClass,
  inactiveClass,
}: {
  active: boolean;
  label: string;
  onClick: () => void;
  activeClass: string;
  inactiveClass: string;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={cn(
        "relative inline-flex shrink-0 items-center justify-center rounded-xl border px-3.5 py-1.5 text-xs transition-[transform,background-color,border-color,color] duration-200 active:scale-95",
        active ? activeClass : inactiveClass,
      )}
    >
      {label}
    </button>
  );
}

export function MovieFilters({
  value,
  onChange,
  genres = [],
  genre,
  onGenreChange,
}: {
  value: AgeRating | "ALL";
  onChange: (value: AgeRating | "ALL") => void;
  genres?: string[];
  genre?: string | "ALL";
  onGenreChange?: (value: string | "ALL") => void;
}) {
  const ratingOptions = ["ALL", ...AGE_RATINGS] as const;
  const showGenres = Boolean(onGenreChange) && genres.length > 0;
  const selectedGenre = genre ?? "ALL";

  return (
    <div className="flex flex-col gap-3">
      <div className="space-y-1.5">
        <p className="text-[11px] font-semibold uppercase tracking-[0.18em] text-gray-500">Độ tuổi</p>
        <ChipRow>
          {ratingOptions.map((option) => {
            const conf = ratingConfig[option];
            return (
              <Chip
                key={option}
                active={value === option}
                label={conf.label}
                onClick={() => onChange(option)}
                activeClass={conf.activeClass}
                inactiveClass={conf.inactiveClass}
              />
            );
          })}
        </ChipRow>
      </div>

      {showGenres ? (
        <div className="space-y-1.5">
          <p className="text-[11px] font-semibold uppercase tracking-[0.18em] text-gray-500">Thể loại</p>
          <ChipRow>
            <Chip
              active={selectedGenre === "ALL"}
              label="Tất cả thể loại"
              onClick={() => onGenreChange?.("ALL")}
              activeClass="bg-teal-400 text-black border-teal-300 font-bold shadow-lg shadow-teal-500/25"
              inactiveClass="bg-white/5 text-gray-300 border-white/10 hover:border-teal-400/40 hover:text-white"
            />
            {genres.map((item) => (
              <Chip
                key={item}
                active={selectedGenre === item}
                label={item}
                onClick={() => onGenreChange?.(item)}
                activeClass="bg-teal-400 text-black border-teal-300 font-bold shadow-lg shadow-teal-500/25"
                inactiveClass="bg-teal-500/10 text-teal-200 border-teal-500/25 hover:bg-teal-500/20"
              />
            ))}
          </ChipRow>
        </div>
      ) : null}
    </div>
  );
}
