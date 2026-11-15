import "dotenv/config";
import { connectMongo } from "../src/db/mongo.ts";
import {
  listMovies,
  listShowtimesByMovieSlug,
  rebuildShowtimesForNowShowing,
} from "../src/helpers/catalog-store.ts";

await connectMongo();
const result = await rebuildShowtimesForNowShowing();
const movies = (await listMovies()).filter((m) => m.nowShowing);
const samples = [];
for (const movie of movies.slice(0, 5)) {
  const shows = (await listShowtimesByMovieSlug(movie.slug))
    .filter((s) => new Date(s.startsAt).getTime() > Date.now())
    .sort((a, b) => a.startsAt.localeCompare(b.startsAt));
  const byDay = new Map();
  for (const show of shows) {
    const day = show.startsAt.slice(0, 10);
    byDay.set(day, (byDay.get(day) ?? 0) + 1);
  }
  const counts = [...byDay.values()];
  samples.push({
    title: movie.title,
    days: byDay.size,
    minPerDay: Math.min(...counts),
    maxPerDay: Math.max(...counts),
    total: shows.length,
  });
}
console.log(JSON.stringify({ result, samples }, null, 2));
process.exit(0);
