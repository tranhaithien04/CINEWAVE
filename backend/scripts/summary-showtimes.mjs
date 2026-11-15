import "dotenv/config";
import { connectMongo } from "../src/db/mongo.ts";
import { listMovies, listShowtimes, listShowtimesByMovieSlug } from "../src/helpers/catalog-store.ts";

await connectMongo();
const movies = (await listMovies()).filter((m) => m.nowShowing);
const all = await listShowtimes();
const upcoming = all.filter((s) => !s.closed && new Date(s.startsAt).getTime() > Date.now());
const byMovie = [];
for (const m of movies) {
  const shows = (await listShowtimesByMovieSlug(m.slug)).filter((s) => new Date(s.startsAt).getTime() > Date.now());
  const days = [...new Set(shows.map((s) => s.startsAt.slice(0, 10)))];
  byMovie.push({ title: m.title, showtimes: shows.length, days: days.length });
}
byMovie.sort((a, b) => b.showtimes - a.showtimes);
console.log(
  JSON.stringify(
    {
      nowShowing: movies.length,
      totalUpcomingShowtimes: upcoming.length,
      cinemas: [...new Set(upcoming.map((s) => s.cinema))],
      times: [...new Set(upcoming.map((s) => s.startsAt.slice(11, 16)))].sort(),
      sample: byMovie.slice(0, 8),
      newest: byMovie.filter((m) =>
        ["Kamen Rider", "Always Lisa", "Paradise Lost", "Paket Santet"].some((t) => m.title.includes(t.split(" ")[0])),
      ),
    },
    null,
    2,
  ),
);
process.exit(0);
