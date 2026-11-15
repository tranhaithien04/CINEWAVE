import { listMovies, listShowtimes } from "../helpers/catalog-store.js";
import { DomainError } from "../models/errors.js";
import type { MovieRecord, ShowtimeRecord } from "../models/catalog.js";
import {
  extractFunctionCalls,
  extractText,
  generateContent,
  type GeminiContent,
  type GeminiFunctionDeclaration,
} from "./gemini.service.js";

const TZ = "Asia/Ho_Chi_Minh";
const dayKeyFmt = new Intl.DateTimeFormat("en-CA", { timeZone: TZ });
const dayLabelFmt = new Intl.DateTimeFormat("vi-VN", {
  weekday: "short",
  day: "2-digit",
  month: "2-digit",
  timeZone: TZ,
});
const timeFmt = new Intl.DateTimeFormat("vi-VN", {
  hour: "2-digit",
  minute: "2-digit",
  timeZone: TZ,
});

const MAX_AGENT_STEPS = 5;
/** Giữ suất trong horizon dài hơn để gợi ý ngày khác / suất gần giờ. */
const SHOWTIME_HORIZON_DAYS = 10;
const FLEX_WINDOW_MIN = 120;
const FIXED_WINDOW_MIN = 35;
const NEAR_FALLBACK_MIN = 180;

export type ChatHistoryItem = {
  role: "user" | "assistant";
  content: string;
};

export type ChatContext = {
  lastMovieSlug?: string;
  lastIntent?: string;
};

export type ChatLink = {
  label: string;
  href: string;
  kind: "movie" | "booking" | "list";
};

export type ChatShowtimeCard = {
  id: string;
  movieSlug: string;
  movieTitle: string;
  cinema: string;
  room: string;
  startsAt: string;
  priceBase: number;
  bookingHref: string;
  label: string;
};

export type ChatMovieCard = {
  slug: string;
  title: string;
  genres: string[];
  rating: string;
  href: string;
  actors?: string;
};

export type ChatReply = {
  reply: string;
  intent: string;
  links: ChatLink[];
  showtimes: ChatShowtimeCard[];
  movies: ChatMovieCard[];
  quickReplies: string[];
  context: ChatContext;
};

type AgentAnswer = {
  reply: string;
  intent?: string;
  movieSlugs?: string[];
  showtimeIds?: string[];
  quickReplies?: string[];
  lastMovieSlug?: string;
  leadToBooking?: boolean;
};

const TOOLS: GeminiFunctionDeclaration[] = [
  {
    name: "search_movies",
    description:
      "Tìm phim theo tên, thể loại, diễn viên, đạo diễn, trạng thái (đang/sắp chiếu), hoặc chủ đề nội dung chung (không spoil).",
    parameters: {
      type: "object",
      properties: {
        query: { type: "string", description: "Từ khóa tên phim (có thể bỏ trống)" },
        genre: { type: "string", description: "Thể loại, ví dụ: kinh dị, hành động, tình cảm" },
        actor: { type: "string", description: "Tên diễn viên cần khớp" },
        director: { type: "string", description: "Tên đạo diễn" },
        theme: {
          type: "string",
          description:
            "Chủ đề nội dung chung không spoil, ví dụ: cặp đôi yêu nhau gặp trắc trở, sinh tồn ngoài không gian, kho báu",
        },
        status: {
          type: "string",
          enum: ["now_showing", "upcoming", "all"],
          description: "now_showing=đang chiếu, upcoming=sắp chiếu, all=cả hai",
        },
        limit: { type: "number", description: "Số phim tối đa (mặc định 8)" },
      },
    },
  },
  {
    name: "search_showtimes",
    description:
      "Tìm suất chiếu. Hỗ trợ giờ linh hoạt (sớm/trễ hơn), khung giờ cố định (chỉ rảnh X giờ), gợi ý phim khác cùng giờ, hoặc ngày khác còn suất phù hợp.",
    parameters: {
      type: "object",
      properties: {
        movieSlug: { type: "string", description: "Slug phim nếu đã biết" },
        movieTitle: { type: "string", description: "Tên phim nếu chưa có slug" },
        aroundTime: {
          type: "string",
          description: "Giờ muốn xem, ví dụ 8h, 15:00, 18h30, chiều, tối",
        },
        timePreference: {
          type: "string",
          enum: ["flexible", "fixed"],
          description:
            "flexible=hỏi có suất gần giờ X không (ưu tiên sớm/trễ hơn một chút). fixed=chỉ rảnh đúng khung giờ X (ưu tiên đúng giờ, rồi phim khác / ngày khác).",
        },
        day: {
          type: "string",
          description: "today | tomorrow | any | hoặc ngày YYYY-MM-DD",
        },
        cinema: { type: "string", description: "Tên rạp nếu có" },
        includeAlternatives: {
          type: "boolean",
          description: "Nếu không khớp phim+giờ, tìm phim khác cùng giờ và ngày khác có suất phù hợp (mặc định true)",
        },
        limit: { type: "number", description: "Số suất tối đa mỗi nhóm (mặc định 8)" },
      },
    },
  },
  {
    name: "get_movie_details",
    description:
      "Lấy chi tiết một phim: diễn viên, đạo diễn, thời lượng, năm/công chiếu, thể loại, mô tả chung (không spoil), suất sắp tới.",
    parameters: {
      type: "object",
      properties: {
        movieSlug: { type: "string" },
        movieTitle: { type: "string" },
      },
    },
  },
];

function dayKey(iso: string) {
  return dayKeyFmt.format(new Date(iso));
}

function formatDay(iso: string) {
  return dayLabelFmt.format(new Date(iso));
}

function formatTime(iso: string) {
  return timeFmt.format(new Date(iso));
}

function vnParts(date = new Date()) {
  const parts = new Intl.DateTimeFormat("en-GB", {
    timeZone: TZ,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  }).formatToParts(date);
  const get = (type: Intl.DateTimeFormatPartTypes) => parts.find((p) => p.type === type)?.value ?? "0";
  return {
    year: Number(get("year")),
    month: Number(get("month")),
    day: Number(get("day")),
    hour: Number(get("hour")),
    minute: Number(get("minute")),
  };
}

function vnNowMs() {
  const p = vnParts();
  return Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute);
}

function showtimeLocalMs(iso: string) {
  const p = vnParts(new Date(iso));
  return Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute);
}

function normalize(text: string) {
  return text
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/đ/g, "d")
    .replace(/[^a-z0-9:\s]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function movieHref(slug: string) {
  return `/movies/${slug}`;
}

function bookingHref(showtimeId: string) {
  return `/showtimes/${showtimeId}/seats`;
}

function spoilerSafeBlurb(description: string, maxLen = 160) {
  const cleaned = description.replace(/\s+/g, " ").trim();
  if (cleaned.length <= maxLen) return cleaned;
  const cut = cleaned.slice(0, maxLen);
  const lastSpace = cut.lastIndexOf(" ");
  return `${(lastSpace > 80 ? cut.slice(0, lastSpace) : cut).trim()}…`;
}

function toMovieCard(movie: MovieRecord): ChatMovieCard {
  return {
    slug: movie.slug,
    title: movie.title,
    genres: movie.genres,
    rating: movie.rating,
    href: movieHref(movie.slug),
    actors: movie.actors,
  };
}

function toShowtimeCard(show: ShowtimeRecord, movie: MovieRecord): ChatShowtimeCard {
  return {
    id: show.id,
    movieSlug: movie.slug,
    movieTitle: movie.title,
    cinema: show.cinema,
    room: show.room,
    startsAt: show.startsAt,
    priceBase: show.priceBase,
    bookingHref: bookingHref(show.id),
    label: `${formatTime(show.startsAt)} · ${formatDay(show.startsAt)} · ${show.cinema}`,
  };
}

function mapShowRow(s: ShowtimeRecord, movies: MovieRecord[]) {
  const m = movies.find((item) => item.slug === s.movieSlug);
  return {
    id: s.id,
    movieSlug: s.movieSlug,
    movieTitle: m?.title ?? s.movieSlug,
    cinema: s.cinema,
    room: s.room,
    startsAt: s.startsAt,
    timeLabel: `${formatTime(s.startsAt)} · ${formatDay(s.startsAt)}`,
    dayKey: dayKey(s.startsAt),
    dayLabel: formatDay(s.startsAt),
    minutesFromTarget: undefined as number | undefined,
    priceBase: s.priceBase,
    bookingHref: bookingHref(s.id),
    movieHref: movieHref(s.movieSlug),
  };
}

function upcoming(showtimes: ShowtimeRecord[]) {
  const cutoff = vnNowMs() - 5 * 60 * 1000;
  return showtimes
    .filter((show) => !show.closed && showtimeLocalMs(show.startsAt) >= cutoff)
    .sort((a, b) => new Date(a.startsAt).getTime() - new Date(b.startsAt).getTime());
}

function scoreTitle(query: string, title: string) {
  const q = normalize(query);
  const t = normalize(title);
  if (!q || !t) return 0;
  if (q.includes(t) || t.includes(q)) return 100;
  const qTokens = q.split(" ").filter((w) => w.length > 1);
  const tTokens = new Set(t.split(" "));
  if (!qTokens.length) return 0;
  const hit = qTokens.filter((token) => [...tTokens].some((part) => part.includes(token) || token.includes(part))).length;
  return (hit / qTokens.length) * 80;
}

function scoreTheme(theme: string, movie: MovieRecord) {
  const needle = normalize(theme);
  if (!needle) return 0;
  const hay = normalize(
    [movie.description, movie.title, movie.genres.join(" "), movie.actors ?? "", movie.director ?? ""].join(" "),
  );
  const tokens = needle.split(" ").filter((w) => w.length > 2);
  if (!tokens.length) return hay.includes(needle) ? 80 : 0;
  const hit = tokens.filter((token) => hay.includes(token)).length;
  const ratio = hit / tokens.length;
  if (ratio < 0.35) return 0;
  return ratio * 100;
}

function findMovie(movies: MovieRecord[], slug?: string, title?: string) {
  if (slug) {
    const bySlug = movies.find((m) => m.slug === slug);
    if (bySlug) return bySlug;
  }
  if (title) {
    const ranked = [...movies]
      .map((m) => ({ m, score: scoreTitle(title, m.title) }))
      .filter((item) => item.score >= 30)
      .sort((a, b) => b.score - a.score);
    return ranked[0]?.m ?? null;
  }
  return null;
}

function parseAroundMinutes(raw?: string): { minutes: number; windowMin: number; label: string } | null {
  if (!raw) return null;
  const n = normalize(raw);
  if (/\b(sang|morning)\b/.test(n)) return { minutes: 10 * 60, windowMin: 180, label: "buổi sáng" };
  if (/\b(trua|noon)\b/.test(n)) return { minutes: 12 * 60 + 30, windowMin: 120, label: "buổi trưa" };
  if (/\b(chieu|afternoon)\b/.test(n)) return { minutes: 15 * 60, windowMin: 180, label: "buổi chiều" };
  if (/\b(toi|dem|evening|night)\b/.test(n)) return { minutes: 20 * 60, windowMin: 180, label: "buổi tối" };

  const clock = n.match(/\b(\d{1,2})(?:[:h](\d{2}))?\s*(h|gio|g)?\s*(sang|chieu|toi|dem|am|pm)?\b/);
  if (!clock) return null;
  let hour = Number(clock[1]);
  const minute = clock[2] ? Number(clock[2]) : 0;
  const meridiem = clock[4] ?? "";
  const hasEveningCue = /\b(chieu|toi|dem|pm)\b/.test(n);
  const hasMorningCue = /\b(sang|am)\b/.test(n);
  if (meridiem === "chieu" || meridiem === "toi" || meridiem === "dem" || meridiem === "pm" || hasEveningCue) {
    if (hour < 12) hour += 12;
  } else if (meridiem === "sang" || meridiem === "am" || hasMorningCue) {
    if (hour === 12) hour = 0;
  } else if (!clock[2] && hour >= 1 && hour <= 5) {
    // 1h–5h không ghi buổi → mặc định chiều (13–17)
    hour += 12;
  }
  // 6h–11h không ghi buổi: giữ nguyên (ví dụ "8h" = 08:00)
  if (hour > 23 || minute > 59) return null;
  const label = `${hour}:${String(minute).padStart(2, "0")}`;
  return { minutes: hour * 60 + minute, windowMin: 90, label };
}

function minutesOfDay(iso: string) {
  const p = vnParts(new Date(iso));
  return p.hour * 60 + p.minute;
}

function minuteDiff(a: number, b: number) {
  const raw = Math.abs(a - b);
  return Math.min(raw, 24 * 60 - raw);
}

function targetDayKeys(day?: string): string[] | null {
  if (!day || day === "any") return null;
  const p = vnParts();
  if (day === "today") {
    return [dayKeyFmt.format(new Date(Date.UTC(p.year, p.month - 1, p.day)))];
  }
  if (day === "tomorrow") {
    return [dayKeyFmt.format(new Date(Date.UTC(p.year, p.month - 1, p.day + 1)))];
  }
  if (/^\d{4}-\d{2}-\d{2}$/.test(day)) return [day];
  return null;
}

function asString(value: unknown) {
  return typeof value === "string" ? value.trim() : undefined;
}

function asBool(value: unknown) {
  return typeof value === "boolean" ? value : undefined;
}

function asNumber(value: unknown, fallback: number) {
  return typeof value === "number" && Number.isFinite(value) ? value : fallback;
}

function sortByNearness(list: ShowtimeRecord[], targetMinutes: number) {
  return [...list].sort((a, b) => {
    const da = minuteDiff(minutesOfDay(a.startsAt), targetMinutes);
    const db = minuteDiff(minutesOfDay(b.startsAt), targetMinutes);
    return da - db || new Date(a.startsAt).getTime() - new Date(b.startsAt).getTime();
  });
}

function filterByWindow(list: ShowtimeRecord[], targetMinutes: number, windowMin: number) {
  return list.filter((s) => minuteDiff(minutesOfDay(s.startsAt), targetMinutes) <= windowMin);
}

function annotateNearness(rows: ReturnType<typeof mapShowRow>[], targetMinutes?: number) {
  if (targetMinutes == null) return rows;
  return rows.map((row) => ({
    ...row,
    minutesFromTarget: minuteDiff(minutesOfDay(row.startsAt), targetMinutes),
  }));
}

async function runTool(
  name: string,
  args: Record<string, unknown>,
  movies: MovieRecord[],
  showtimes: ShowtimeRecord[],
) {
  if (name === "search_movies") {
    const query = asString(args.query);
    const genre = asString(args.genre);
    const actor = asString(args.actor);
    const director = asString(args.director);
    const theme = asString(args.theme);
    const status = asString(args.status) ?? "all";
    const limit = Math.min(12, Math.max(1, asNumber(args.limit, 8)));

    let list = [...movies];
    if (status === "now_showing") list = list.filter((m) => m.nowShowing);
    if (status === "upcoming") list = list.filter((m) => !m.nowShowing);
    if (genre) {
      const g = normalize(genre);
      list = list.filter((m) => m.genres.some((item) => normalize(item).includes(g) || g.includes(normalize(item))));
    }
    if (actor) {
      const a = normalize(actor);
      list = list.filter((m) => normalize(m.actors ?? "").includes(a));
    }
    if (director) {
      const d = normalize(director);
      list = list.filter((m) => normalize(m.director ?? "").includes(d));
    }

    if (query || theme) {
      list = list
        .map((movie) => {
          const titleScore = query ? scoreTitle(query, movie.title) : 0;
          const themeScore = theme ? scoreTheme(theme, movie) : 0;
          return { movie, score: Math.max(titleScore, themeScore * 0.95) };
        })
        .filter((item) => item.score >= 30)
        .sort((a, b) => b.score - a.score)
        .map((item) => item.movie);
    } else if (status === "all" && !genre && !actor && !director) {
      // Mặc định ưu tiên đang chiếu khi không có bộ lọc
      list = [...list].sort((a, b) => Number(b.nowShowing) - Number(a.nowShowing));
    }

    return {
      count: list.length,
      movies: list.slice(0, limit).map((m) => ({
        slug: m.slug,
        title: m.title,
        genres: m.genres,
        rating: m.rating,
        durationMin: m.durationMin,
        year: m.year ?? null,
        nowShowing: m.nowShowing,
        statusLabel: m.nowShowing ? "Đang chiếu" : "Sắp chiếu",
        director: m.director ?? null,
        actors: m.actors ?? null,
        blurb: spoilerSafeBlurb(m.description),
        href: movieHref(m.slug),
      })),
    };
  }

  if (name === "get_movie_details") {
    const movie = findMovie(movies, asString(args.movieSlug), asString(args.movieTitle));
    if (!movie) return { found: false, hint: "Không tìm thấy phim. Hãy thử tên gần đúng hoặc hỏi phim đang chiếu." };
    const shows = showtimes.filter((s) => s.movieSlug === movie.slug).slice(0, 10);
    return {
      found: true,
      movie: {
        slug: movie.slug,
        title: movie.title,
        blurb: spoilerSafeBlurb(movie.description, 220),
        genres: movie.genres,
        rating: movie.rating,
        durationMin: movie.durationMin,
        durationLabel: `${movie.durationMin} phút`,
        year: movie.year ?? null,
        releaseHint: movie.year ? `Năm / công chiếu khoảng ${movie.year}` : "Chưa có ngày công chiếu chi tiết",
        director: movie.director ?? null,
        actors: movie.actors ?? null,
        nowShowing: movie.nowShowing,
        statusLabel: movie.nowShowing ? "Đang chiếu" : "Sắp chiếu",
        href: movieHref(movie.slug),
        note: "Chỉ nêu nội dung chung, không spoil chi tiết cốt truyện.",
      },
      upcomingShowtimes: shows.map((s) => ({
        id: s.id,
        cinema: s.cinema,
        room: s.room,
        startsAt: s.startsAt,
        timeLabel: `${formatTime(s.startsAt)} · ${formatDay(s.startsAt)}`,
        priceBase: s.priceBase,
        bookingHref: bookingHref(s.id),
      })),
    };
  }

  if (name === "search_showtimes") {
    const limit = Math.min(12, Math.max(1, asNumber(args.limit, 8)));
    const movie = findMovie(movies, asString(args.movieSlug), asString(args.movieTitle));
    const around = parseAroundMinutes(asString(args.aroundTime));
    const preference = asString(args.timePreference) === "fixed" ? "fixed" : "flexible";
    const dayKeys = targetDayKeys(asString(args.day));
    const cinema = asString(args.cinema);
    const includeAlternatives = asBool(args.includeAlternatives) ?? true;

    let base = [...showtimes];
    if (cinema) {
      const c = normalize(cinema);
      base = base.filter((s) => normalize(s.cinema).includes(c));
    }

    const forMovie = movie ? base.filter((s) => s.movieSlug === movie.slug) : base;
    const forDay = (list: ShowtimeRecord[]) =>
      dayKeys ? list.filter((s) => dayKeys.includes(dayKey(s.startsAt))) : list;

    const windowMin = around
      ? preference === "fixed"
        ? Math.min(around.windowMin, FIXED_WINDOW_MIN)
        : Math.max(around.windowMin, FLEX_WINDOW_MIN)
      : 0;

    let primaryList = forDay(forMovie);
    let earlier: ShowtimeRecord[] = [];
    let later: ShowtimeRecord[] = [];
    let nearMiss: ShowtimeRecord[] = [];

    if (around) {
      const scoped = sortByNearness(primaryList, around.minutes);
      const inWindow = filterByWindow(scoped, around.minutes, windowMin);
      primaryList = inWindow;
      earlier = scoped
        .filter((s) => {
          const m = minutesOfDay(s.startsAt);
          const d = m - around.minutes;
          const wrapped = d < -12 * 60 ? d + 24 * 60 : d;
          return wrapped < 0 && minuteDiff(m, around.minutes) <= NEAR_FALLBACK_MIN;
        })
        .slice(0, limit);
      later = scoped
        .filter((s) => {
          const m = minutesOfDay(s.startsAt);
          const d = m - around.minutes;
          const wrapped = d > 12 * 60 ? d - 24 * 60 : d;
          return wrapped > 0 && minuteDiff(m, around.minutes) <= NEAR_FALLBACK_MIN;
        })
        .slice(0, limit);
      if (!inWindow.length) {
        nearMiss = filterByWindow(scoped, around.minutes, NEAR_FALLBACK_MIN).slice(0, limit);
      }
    } else {
      primaryList = primaryList.slice(0, limit * 2);
    }

    // Phim khác cùng khung giờ (khi user cố định giờ, hoặc phim đích không có suất gần)
    let alternativeMoviesAtTime: ShowtimeRecord[] = [];
    if (around && includeAlternatives && (preference === "fixed" || !primaryList.length)) {
      const others = forDay(base).filter((s) => !movie || s.movieSlug !== movie.slug);
      alternativeMoviesAtTime = sortByNearness(
        filterByWindow(others, around.minutes, preference === "fixed" ? FIXED_WINDOW_MIN : FLEX_WINDOW_MIN),
        around.minutes,
      ).slice(0, limit);
    }

    // Ngày khác còn suất gần giờ mong muốn cho đúng phim
    let nextAvailableDays: Array<{
      dayKey: string;
      dayLabel: string;
      bestTimeLabel: string;
      showtimeId: string;
      minutesFromTarget: number;
    }> = [];
    if (around && movie && includeAlternatives && (!primaryList.length || preference === "fixed")) {
      const otherDays = sortByNearness(
        filterByWindow(
          base.filter((s) => s.movieSlug === movie.slug),
          around.minutes,
          preference === "fixed" ? FIXED_WINDOW_MIN + 15 : FLEX_WINDOW_MIN,
        ),
        around.minutes,
      );
      const seen = new Set<string>();
      for (const show of otherDays) {
        const key = dayKey(show.startsAt);
        if (dayKeys?.includes(key)) continue;
        if (seen.has(key)) continue;
        seen.add(key);
        nextAvailableDays.push({
          dayKey: key,
          dayLabel: formatDay(show.startsAt),
          bestTimeLabel: formatTime(show.startsAt),
          showtimeId: show.id,
          minutesFromTarget: minuteDiff(minutesOfDay(show.startsAt), around.minutes),
        });
        if (nextAvailableDays.length >= 5) break;
      }
    }

    const matches = (primaryList.length ? primaryList : nearMiss).slice(0, limit);
    const hasExactOrNear = primaryList.length > 0;
    const guidance = !around
      ? movie
        ? matches.length
          ? "Có suất sắp tới cho phim này."
          : "Chưa có suất sắp tới cho phim này."
        : matches.length
          ? "Đây là các suất sắp tới."
          : "Chưa tìm thấy suất phù hợp."
      : hasExactOrNear
        ? preference === "fixed"
          ? `Có suất quanh ${around.label} (khung giờ cố định).`
          : `Có suất gần ${around.label}; có thể gợi ý sớm/trễ hơn một chút.`
        : preference === "fixed"
          ? alternativeMoviesAtTime.length || nextAvailableDays.length
            ? `Không có suất đúng khung ${around.label} cho phim này. Đã tìm phim khác cùng giờ và/hoặc ngày khác còn suất phù hợp.`
            : `Không có suất quanh ${around.label}. Mời khách chọn lại giờ/phim khác.`
          : earlier.length || later.length || nextAvailableDays.length || alternativeMoviesAtTime.length
            ? `Không khớp sát ${around.label}. Gợi ý suất sớm/trễ hơn, ngày khác, hoặc phim khác.`
            : `Không tìm được suất quanh ${around.label}. Mời khách chọn lại.`;

    return {
      movieSlug: movie?.slug ?? null,
      movieTitle: movie?.title ?? null,
      timePreference: preference,
      aroundLabel: around?.label ?? null,
      guidance,
      hasExactOrNear,
      count: matches.length,
      matches: annotateNearness(
        matches.map((s) => mapShowRow(s, movies)),
        around?.minutes,
      ),
      earlierNearby: annotateNearness(
        earlier.slice(0, 4).map((s) => mapShowRow(s, movies)),
        around?.minutes,
      ),
      laterNearby: annotateNearness(
        later.slice(0, 4).map((s) => mapShowRow(s, movies)),
        around?.minutes,
      ),
      alternativeMoviesAtTime: annotateNearness(
        alternativeMoviesAtTime.map((s) => mapShowRow(s, movies)),
        around?.minutes,
      ),
      nextAvailableDays,
      // Giữ field showtimes để tương thích nếu model đọc field cũ
      showtimes: annotateNearness(
        matches.map((s) => mapShowRow(s, movies)),
        around?.minutes,
      ),
    };
  }

  return { error: `Unknown tool: ${name}` };
}

function systemPrompt(nowLabel: string, context: ChatContext) {
  return `Bạn là CineWave Agent — trợ lý đặt vé xem phim của rạp CineWave (Việt Nam).
Thời gian hiện tại (Asia/Ho_Chi_Minh): ${nowLabel}.
Ngữ cảnh gần nhất: lastMovieSlug=${context.lastMovieSlug ?? "null"}.

PHẠM VI:
- Chỉ trả lời về phim ảnh, suất chiếu, thể loại, diễn viên, đạo diễn, thời lượng, năm/công chiếu, nội dung CHUNG, đặt vé.
- KHÔNG tiết lộ / tra cứu thông tin khách hàng khác, booking của người khác, email, ghế đã đặt của người khác, dữ liệu cá nhân.
- Nếu hỏi ngoài phạm vi phim ảnh: lịch sự từ chối và kéo về hỗ trợ đặt vé / thông tin phim.

NỘI DUNG PHIM:
- Chỉ mô tả chung (blurb/theme/thể loại). CẤM spoil twist, cái kết, chi tiết cốt truyện sâu.
- Ví dụ được phép: "phim về cặp đôi yêu nhau nhưng gặp trắc trở", "sinh tồn ngoài không gian".
- Trả lời được: diễn viên là ai, thời lượng, ngày/năm công chiếu (year), phim đang chiếu, phim sắp chiếu, thể loại.

SUẤT CHIẾU — QUY TẮC BẮT BUỘC:
1) "8h có suất phim A không?" → timePreference=flexible + search_showtimes.
   - Có suất gần giờ thì nêu rõ; nếu lệch thì đề xuất suất sớm hơn / trễ hơn một chút (earlierNearby / laterNearby).
2) "Mình chỉ rảnh đúng tầm 8h" / "chỉ rảnh khung 8h" → timePreference=fixed.
   - Ưu tiên suất đúng khung; nếu phim A không có: đề xuất phim khác cùng giờ (alternativeMoviesAtTime).
   - Nếu vẫn không: nêu nextAvailableDays (ngày nào phim A còn suất gần giờ đó).
   - Nếu không có gì phù hợp: báo khách chọn lại giờ/phim, đưa quickReplies gợi ý.
3) Không bịa suất. Chỉ dùng dữ liệu tool.
4) Khi khách chốt xem / đặt vé: leadToBooking=true + showtimeIds + lastMovieSlug.

TOOL:
- Dùng search_movies / search_showtimes / get_movie_details trước khi trả lời dữ liệu catalog.
- status=now_showing hoặc upcoming khi hỏi đang chiếu / sắp chiếu.
- theme khi hỏi theo nội dung chung.

Trả lời tiếng Việt, ngắn gọn, thân thiện.
Sau khi đủ dữ liệu, trả lời BẮT BUỘC bằng JSON thuần (không markdown):
{
  "reply": "câu trả lời cho người dùng",
  "intent": "showtimes|movie_info|genre|theme|booking|greeting|other",
  "movieSlugs": ["slug-phim"],
  "showtimeIds": ["id-suat"],
  "quickReplies": ["gợi ý ngắn"],
  "lastMovieSlug": "slug hoặc null",
  "leadToBooking": false
}
Ưu tiên đưa showtimeIds từ matches; nếu flexible thì có thể thêm earlierNearby/laterNearby; nếu fixed thì ưu tiên alternativeMoviesAtTime hoặc nextAvailableDays.showtimeId.`;
}

function parseAgentAnswer(raw: string): AgentAnswer {
  const fenced = raw.match(/```(?:json)?\s*([\s\S]*?)```/i);
  const candidate = (fenced?.[1] ?? raw).trim();
  const start = candidate.indexOf("{");
  const end = candidate.lastIndexOf("}");
  if (start >= 0 && end > start) {
    try {
      const parsed = JSON.parse(candidate.slice(start, end + 1)) as AgentAnswer;
      if (parsed && typeof parsed.reply === "string") return parsed;
    } catch {
      // fall through
    }
  }
  return {
    reply: raw.replace(/```json|```/g, "").trim() || "Mình chưa lấy được dữ liệu phù hợp. Bạn thử hỏi lại giúp mình nhé.",
    intent: "other",
    movieSlugs: [],
    showtimeIds: [],
    quickReplies: ["Tầm 8h có suất nào?", "Phim đang chiếu", "Phim tình cảm"],
  };
}

function buildHistoryContents(history: ChatHistoryItem[], message: string): GeminiContent[] {
  const contents: GeminiContent[] = [];
  for (const item of history.slice(-8)) {
    if (!item.content.trim()) continue;
    contents.push({
      role: item.role === "assistant" ? "model" : "user",
      parts: [{ text: item.content.slice(0, 1200) }],
    });
  }
  contents.push({ role: "user", parts: [{ text: message }] });
  return contents;
}

function hydrateReply(
  answer: AgentAnswer,
  movies: MovieRecord[],
  showtimes: ShowtimeRecord[],
  context: ChatContext,
): ChatReply {
  const movieMap = new Map(movies.map((m) => [m.slug, m]));
  const showMap = new Map(showtimes.map((s) => [s.id, s]));

  const movieCards = (answer.movieSlugs ?? [])
    .map((slug) => movieMap.get(slug))
    .filter((m): m is MovieRecord => Boolean(m))
    .slice(0, 6)
    .map(toMovieCard);

  let showCards = (answer.showtimeIds ?? [])
    .map((id) => {
      const show = showMap.get(id);
      const movie = show ? movieMap.get(show.movieSlug) : undefined;
      return show && movie ? toShowtimeCard(show, movie) : null;
    })
    .filter((item): item is ChatShowtimeCard => Boolean(item))
    .slice(0, 8);

  const focusSlug = answer.lastMovieSlug || movieCards[0]?.slug || context.lastMovieSlug;
  if (answer.leadToBooking && !showCards.length && focusSlug) {
    const movie = movieMap.get(focusSlug);
    if (movie) {
      showCards = showtimes
        .filter((s) => s.movieSlug === focusSlug)
        .slice(0, 5)
        .map((s) => toShowtimeCard(s, movie));
      if (!movieCards.some((m) => m.slug === movie.slug)) movieCards.unshift(toMovieCard(movie));
    }
  }

  const links: ChatLink[] = [];
  if (answer.leadToBooking || showCards.length) {
    for (const show of showCards.slice(0, 3)) {
      links.push({
        label: `Đặt vé ${formatTime(show.startsAt)} · ${show.movieTitle}`,
        href: show.bookingHref,
        kind: "booking",
      });
    }
  }
  for (const movie of movieCards.slice(0, 2)) {
    links.push({ label: `Trang phim ${movie.title}`, href: movie.href, kind: "movie" });
  }
  if (!links.length) {
    links.push({ label: "Xem danh sách phim", href: "/movies", kind: "list" });
  }

  return {
    reply: answer.reply,
    intent: answer.intent || (showCards.length ? "showtimes" : "other"),
    links,
    showtimes: showCards,
    movies: movieCards,
    quickReplies: (answer.quickReplies ?? []).filter(Boolean).slice(0, 4),
    context: {
      lastMovieSlug: answer.lastMovieSlug || focusSlug || context.lastMovieSlug,
      lastIntent: answer.intent || context.lastIntent,
    },
  };
}

export async function chat(
  message: string,
  context: ChatContext = {},
  history: ChatHistoryItem[] = [],
): Promise<ChatReply> {
  const trimmed = message.trim();
  if (!trimmed) throw new DomainError("VALIDATION_ERROR", "Vui lòng nhập câu hỏi", 400);
  if (trimmed.length > 500) throw new DomainError("VALIDATION_ERROR", "Câu hỏi quá dài", 400);

  const [movies, showtimesRaw] = await Promise.all([listMovies(), listShowtimes()]);
  const horizonMs = Date.now() + SHOWTIME_HORIZON_DAYS * 24 * 60 * 60 * 1000;
  const showtimes = upcoming(showtimesRaw).filter((show) => new Date(show.startsAt).getTime() <= horizonMs);
  const now = vnParts();
  const nowLabel = `${now.year}-${String(now.month).padStart(2, "0")}-${String(now.day).padStart(2, "0")} ${String(now.hour).padStart(2, "0")}:${String(now.minute).padStart(2, "0")}`;

  const contents = buildHistoryContents(history, trimmed);

  for (let step = 0; step < MAX_AGENT_STEPS; step++) {
    const parts = await generateContent({
      systemInstruction: systemPrompt(nowLabel, context),
      contents,
      tools: TOOLS,
    });

    const calls = extractFunctionCalls(parts);
    if (calls.length) {
      contents.push({ role: "model", parts });
      const responseParts = [];
      for (const call of calls) {
        const result = await runTool(call.name, call.args, movies, showtimes);
        responseParts.push({
          functionResponse: {
            name: call.name,
            response: result as Record<string, unknown>,
          },
        });
      }
      contents.push({ role: "user", parts: responseParts });
      continue;
    }

    const text = extractText(parts);
    const answer = parseAgentAnswer(text);
    return hydrateReply(answer, movies, showtimes, context);
  }

  throw new DomainError("VALIDATION_ERROR", "Agent xử lý quá lâu. Bạn thử hỏi ngắn hơn giúp mình.", 504);
}
