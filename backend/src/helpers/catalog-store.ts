import { randomUUID } from "node:crypto";

import { MovieModel, ShowtimeModel } from "../db/models.js";
import { toPlain, toPlainList } from "../db/mongo.js";
import type { MovieRecord, ShowtimeRecord } from "../models/catalog.js";

const seedMovies: MovieRecord[] = [
  {
    id: "m1",
    slug: "dao-hai-tac",
    title: "Đảo Hải Tặc: Red",
    description: "Cuộc săn lùng kho báu cuối cùng kéo cả thế giới vào một trận hải chiến.",
    durationMin: 128,
    rating: "P",
    posterUrl: "https://images.unsplash.com/photo-1536440136628-849c177e76a1?auto=format&fit=crop&w=600&h=900",
    backdropUrl: "https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?auto=format&fit=crop&w=1600&q=80",
    genres: ["Hành động", "Phiêu lưu"],
    nowShowing: true,
    trailerUrl: "https://www.youtube.com/embed/dQw4w9WgXcQ",
  },
  {
    id: "m2",
    slug: "dem-ha-noi",
    title: "Đêm Hà Nội",
    description: "Một nhà báo lần theo manh mối mất tích giữa những con phố cũ.",
    durationMin: 112,
    rating: "T13",
    posterUrl: "https://images.unsplash.com/photo-1440404653325-ab127d49abc1?auto=format&fit=crop&w=600&h=900",
    backdropUrl: "https://images.unsplash.com/photo-1517604931442-73e72f77c3e9?auto=format&fit=crop&w=1600&q=80",
    genres: ["Tâm lý", "Bí ẩn"],
    nowShowing: true,
  },
  {
    id: "m3",
    slug: "vung-toi",
    title: "Vùng Tối",
    description: "Sinh tồn trong trạm vũ trụ khi tín hiệu Trái Đất biến mất.",
    durationMin: 136,
    rating: "T16",
    posterUrl: "https://images.unsplash.com/photo-1446776811953-b23d57bd21aa?auto=format&fit=crop&w=600&h=900",
    backdropUrl: "https://images.unsplash.com/photo-1462331940025-496dfbfc7564?auto=format&fit=crop&w=1600&q=80",
    genres: ["Khoa học viễn tưởng"],
    nowShowing: true,
  },
  {
    id: "m4",
    slug: "khong-loi-thoat",
    title: "Không Lối Thoát",
    description: "Đêm mưa, một tòa nhà khóa kín, và từng người biến mất.",
    durationMin: 104,
    rating: "T18",
    posterUrl: "https://images.unsplash.com/photo-1478720568477-152d9b164e26?auto=format&fit=crop&w=600&h=900",
    backdropUrl: "https://images.unsplash.com/photo-1485846234645-a62644f84728?auto=format&fit=crop&w=1600&q=80",
    genres: ["Kinh dị", "Giật gân"],
    nowShowing: true,
  },
  {
    id: "m5",
    slug: "mua-he-cuoi",
    title: "Mùa Hè Cuối",
    description: "Ba người bạn trở về quê trước khi mỗi người đi một ngả.",
    durationMin: 118,
    rating: "K",
    posterUrl: "https://images.unsplash.com/photo-1524985069026-dd778a71c7b4?auto=format&fit=crop&w=600&h=900",
    backdropUrl: "https://images.unsplash.com/photo-1517602302552-471fe67acf66?auto=format&fit=crop&w=1600&q=80",
    genres: ["Gia đình", "Tình cảm"],
    nowShowing: false,
  },
  {
    id: "m6",
    slug: "anh-sang-cuoi-cung",
    title: "Ánh Sáng Cuối Cùng",
    description: "Một nhạc sĩ mất trí nhớ lần theo giai điệu duy nhất còn sót lại.",
    durationMin: 124,
    rating: "T13",
    posterUrl: "https://images.unsplash.com/photo-1514320291840-2e0a9bf2a9ae?auto=format&fit=crop&w=600&h=900",
    backdropUrl: "https://images.unsplash.com/photo-1501281668745-f7f57925c3b4?auto=format&fit=crop&w=1600&q=80",
    genres: ["Nhạc kịch", "Tâm lý"],
    nowShowing: false,
  },
];

const seedShowtimes: ShowtimeRecord[] = [
  { id: "st-1", movieSlug: "dao-hai-tac", cinema: "CINEWAVE Landmark 81", room: "IMAX 1", startsAt: "2026-09-13T18:30:00+07:00", priceBase: 120000, closed: false, blockedSeats: [] },
  { id: "st-2", movieSlug: "dao-hai-tac", cinema: "CINEWAVE Landmark 81", room: "IMAX 1", startsAt: "2026-09-13T21:00:00+07:00", priceBase: 140000, closed: false, blockedSeats: [] },
  { id: "st-6", movieSlug: "dao-hai-tac", cinema: "CINEWAVE Landmark 81", room: "IMAX 1", startsAt: "2026-09-14T19:00:00+07:00", priceBase: 130000, closed: false, blockedSeats: [] },
  { id: "st-3", movieSlug: "dem-ha-noi", cinema: "CINEWAVE Vincom", room: "Hall 3", startsAt: "2026-09-13T19:15:00+07:00", priceBase: 95000, closed: false, blockedSeats: [] },
  { id: "st-7", movieSlug: "dem-ha-noi", cinema: "CINEWAVE Vincom", room: "Hall 3", startsAt: "2026-09-14T20:30:00+07:00", priceBase: 95000, closed: false, blockedSeats: [] },
  { id: "st-4", movieSlug: "vung-toi", cinema: "CINEWAVE Vincom", room: "Hall 2", startsAt: "2026-09-13T20:00:00+07:00", priceBase: 110000, closed: false, blockedSeats: [] },
  { id: "st-5", movieSlug: "khong-loi-thoat", cinema: "CINEWAVE Landmark 81", room: "Hall 5", startsAt: "2026-09-13T22:10:00+07:00", priceBase: 105000, closed: false, blockedSeats: [] },
];

export async function ensureCatalogSeed() {
  const count = await MovieModel.countDocuments();
  if (count === 0) {
    await MovieModel.insertMany(seedMovies);
    await ShowtimeModel.insertMany(seedShowtimes);
  }
  await ensureSampleShowtimesForNowShowing();
}

export async function listMovies() {
  const docs = await MovieModel.find().lean();
  return toPlainList<MovieRecord>(docs);
}

export async function getMovieById(id: string) {
  const doc = await MovieModel.findOne({ id }).lean();
  return toPlain<MovieRecord>(doc);
}

export async function getMovieBySlug(slug: string) {
  const doc = await MovieModel.findOne({ slug }).lean();
  return toPlain<MovieRecord>(doc);
}

export async function getMovieByImdbId(imdbId: string) {
  const doc = await MovieModel.findOne({ imdbId }).lean();
  return toPlain<MovieRecord>(doc);
}

export async function getMovieByTmdbId(tmdbId: number) {
  const doc = await MovieModel.findOne({ tmdbId }).lean();
  return toPlain<MovieRecord>(doc);
}

export async function saveMovie(movie: MovieRecord) {
  const doc = await MovieModel.findOneAndUpdate({ id: movie.id }, movie, {
    new: true,
    upsert: true,
  }).lean();
  return toPlain<MovieRecord>(doc)!;
}

export async function removeMovie(id: string) {
  const movie = await MovieModel.findOne({ id }).lean();
  if (!movie) return false;
  await MovieModel.deleteOne({ id });
  await ShowtimeModel.deleteMany({ movieSlug: movie.slug });
  return true;
}

export async function listShowtimes() {
  const docs = await ShowtimeModel.find().lean();
  return toPlainList<ShowtimeRecord>(docs);
}

export async function getShowtimeById(id: string) {
  const doc = await ShowtimeModel.findOne({ id }).lean();
  return toPlain<ShowtimeRecord>(doc);
}

export async function saveShowtime(showtime: ShowtimeRecord) {
  const doc = await ShowtimeModel.findOneAndUpdate({ id: showtime.id }, showtime, {
    new: true,
    upsert: true,
  }).lean();
  return toPlain<ShowtimeRecord>(doc)!;
}

export async function listShowtimesByMovieSlug(movieSlug: string) {
  const docs = await ShowtimeModel.find({ movieSlug }).lean();
  return toPlainList<ShowtimeRecord>(docs);
}

function pad2(value: number) {
  return String(value).padStart(2, "0");
}

function vietnamYmd(offsetDays = 0) {
  const vn = new Date(Date.now() + 7 * 60 * 60 * 1000);
  vn.setUTCDate(vn.getUTCDate() + offsetDays);
  return { y: vn.getUTCFullYear(), m: vn.getUTCMonth() + 1, d: vn.getUTCDate() };
}

function vietnamIso(offsetDays: number, hhmm: string) {
  const { y, m, d } = vietnamYmd(offsetDays);
  return `${y}-${pad2(m)}-${pad2(d)}T${hhmm}:00+07:00`;
}

const UPCOMING_MIN_MS = 15 * 60 * 1000;
const SHOWTIME_HORIZON_DAYS = 14;
/** Mỗi phim mỗi ngày chỉ 3–5 suất (hợp lý cho rạp demo). */
const MIN_SLOTS_PER_DAY = 3;
const MAX_SLOTS_PER_DAY = 5;

const cinemaRooms = [
  { cinema: "CINEWAVE Landmark 81", room: "IMAX 1", priceBase: 140000 },
  { cinema: "CINEWAVE Landmark 81", room: "Hall 5", priceBase: 110000 },
  { cinema: "CINEWAVE Vincom", room: "Hall 2", priceBase: 105000 },
  { cinema: "CINEWAVE Vincom", room: "Hall 3", priceBase: 95000 },
] as const;

const daypartSlots = [
  { time: "10:30", priceDelta: -15000 },
  { time: "13:45", priceDelta: -10000 },
  { time: "16:15", priceDelta: 0 },
  { time: "18:30", priceDelta: 10000 },
  { time: "21:00", priceDelta: 20000 },
] as const;

function hashSlug(value: string) {
  let hash = 0;
  for (let i = 0; i < value.length; i += 1) hash = (hash * 31 + value.charCodeAt(i)) >>> 0;
  return hash;
}

function slotsPerDayFor(movieSlug: string, day: number) {
  const seed = hashSlug(movieSlug);
  return MIN_SLOTS_PER_DAY + ((seed + day) % (MAX_SLOTS_PER_DAY - MIN_SLOTS_PER_DAY + 1));
}

function buildUpcomingShowtimeDocs(movieSlug: string, existingTimeKeys: Set<string>) {
  const docs: ShowtimeRecord[] = [];
  const seed = hashSlug(movieSlug);

  for (let day = 0; day < SHOWTIME_HORIZON_DAYS; day += 1) {
    const target = slotsPerDayFor(movieSlug, day);
    const usedTimes = new Set<string>();
    const roomOffset = (seed + day) % cinemaRooms.length;
    // Duyệt vòng khung giờ để bỏ qua slot đã qua / trùng, vẫn đủ 3–5 suất/ngày
    const order = daypartSlots.map((_, idx) => daypartSlots[(seed + day + idx) % daypartSlots.length]!);

    let added = 0;
    for (let i = 0; i < order.length && added < target; i += 1) {
      const slot = order[i]!;
      if (usedTimes.has(slot.time)) continue;
      const startsAt = vietnamIso(day, slot.time);
      if (new Date(startsAt).getTime() <= Date.now() + UPCOMING_MIN_MS) continue;
      const timeKey = `${movieSlug}|${startsAt}`;
      if (existingTimeKeys.has(timeKey)) continue;

      usedTimes.add(slot.time);
      existingTimeKeys.add(timeKey);
      const venue = cinemaRooms[(roomOffset + added) % cinemaRooms.length]!;
      docs.push({
        id: `st-${randomUUID().slice(0, 8)}`,
        movieSlug,
        cinema: venue.cinema,
        room: venue.room,
        startsAt,
        priceBase: Math.max(85000, venue.priceBase + slot.priceDelta),
        closed: false,
        blockedSeats: [],
      });
      added += 1;
    }
  }
  return docs;
}

export async function ensureShowtimesForNextWeek(movieSlug: string) {
  const existing = await listShowtimesByMovieSlug(movieSlug);
  // Đếm suất tương lai theo ngày — đã đủ 3–5 thì không bù thêm (tránh nhân đôi)
  const future = existing.filter((item) => new Date(item.startsAt).getTime() > Date.now() + UPCOMING_MIN_MS);
  const byDay = new Map<string, number>();
  for (const item of future) {
    const key = item.startsAt.slice(0, 10);
    byDay.set(key, (byDay.get(key) ?? 0) + 1);
  }
  const daysCovered = [...byDay.entries()].filter(([, count]) => count >= MIN_SLOTS_PER_DAY).length;
  if (daysCovered >= SHOWTIME_HORIZON_DAYS - 1) {
    return [];
  }

  const existingTimeKeys = new Set(existing.map((item) => `${movieSlug}|${item.startsAt}`));
  const docs = buildUpcomingShowtimeDocs(movieSlug, existingTimeKeys);
  // Chỉ giữ suất cho những ngày còn thiếu
  const filtered = docs.filter((doc) => (byDay.get(doc.startsAt.slice(0, 10)) ?? 0) < MAX_SLOTS_PER_DAY);
  if (filtered.length) await ShowtimeModel.insertMany(filtered);
  return filtered;
}

export async function ensureSampleShowtimes(movieSlug: string) {
  const existing = await listShowtimesByMovieSlug(movieSlug);
  const future = existing.filter((item) => new Date(item.startsAt).getTime() > Date.now() + UPCOMING_MIN_MS);
  if (future.length >= MIN_SLOTS_PER_DAY) return future;
  return ensureShowtimesForNextWeek(movieSlug);
}

export async function ensureSampleShowtimesForNowShowing() {
  const movies = await listMovies();
  let moviesFilled = 0;
  let showtimesCreated = 0;
  for (const movie of movies) {
    if (!movie.nowShowing) continue;
    try {
      const before = await listShowtimesByMovieSlug(movie.slug);
      const beforeFuture = before.filter((item) => new Date(item.startsAt).getTime() > Date.now()).length;
      const created = await ensureShowtimesForNextWeek(movie.slug);
      if (created.length) {
        moviesFilled += 1;
        showtimesCreated += created.length;
      } else if (beforeFuture === 0) {
        // no-op
      }
    } catch (error) {
      console.warn(`Không tạo suất mẫu cho ${movie.slug}:`, error instanceof Error ? error.message : error);
    }
  }
  return { moviesFilled, showtimesCreated };
}

/** Xóa suất tương lai của phim đang chiếu rồi tạo lại lịch sạch 3–5 suất/ngày × 14 ngày. */
export async function rebuildShowtimesForNowShowing() {
  const movies = (await listMovies()).filter((movie) => movie.nowShowing);
  const all = await listShowtimes();
  const futureIds = all
    .filter(
      (show) =>
        movies.some((movie) => movie.slug === show.movieSlug) &&
        new Date(show.startsAt).getTime() > Date.now() - 60_000,
    )
    .map((show) => show.id);

  let bookingsRemoved = 0;
  if (futureIds.length) {
    const { deleteBookingsByShowtimeIds } = await import("./booking-store.js");
    bookingsRemoved = await deleteBookingsByShowtimeIds(futureIds);
    await removeShowtimesByIds(futureIds);
  }

  let showtimesCreated = 0;
  for (const movie of movies) {
    const docs = buildUpcomingShowtimeDocs(movie.slug, new Set());
    if (docs.length) {
      await ShowtimeModel.insertMany(docs);
      showtimesCreated += docs.length;
    }
  }

  return {
    movies: movies.length,
    showtimesRemoved: futureIds.length,
    bookingsRemoved,
    showtimesCreated,
  };
}

/** Bật đang chiếu + tạo suất mẫu cho phim chưa có suất (phục vụ demo đồ án). */
export async function activateMoviesForScreening(slugs?: string[]) {
  const movies = await listMovies();
  const targets = slugs?.length
    ? movies.filter((movie) => slugs.includes(movie.slug))
    : movies.filter((movie) => !movie.nowShowing);
  let activated = 0;
  let showtimesFilled = 0;
  for (const movie of targets) {
    if (!movie.nowShowing) {
      await saveMovie({ ...movie, nowShowing: true });
      activated += 1;
    }
    const before = await listShowtimesByMovieSlug(movie.slug);
    if (!before.length) {
      await ensureSampleShowtimes(movie.slug);
      showtimesFilled += 1;
    }
  }
  return { activated, showtimesFilled, total: targets.length };
}

export async function removeShowtime(id: string) {
  const result = await ShowtimeModel.deleteOne({ id });
  return result.deletedCount > 0;
}

export async function removeShowtimesByIds(ids: string[]) {
  if (!ids.length) return 0;
  const result = await ShowtimeModel.deleteMany({ id: { $in: ids } });
  return result.deletedCount ?? 0;
}
