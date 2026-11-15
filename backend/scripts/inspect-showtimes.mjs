import "dotenv/config";
import { connectMongo } from "../src/db/mongo.ts";
import { listMovies, listShowtimesByMovieSlug } from "../src/helpers/catalog-store.ts";

await connectMongo();
const movie = (await listMovies()).find((m) => m.nowShowing);
const shows = (await listShowtimesByMovieSlug(movie.slug)).sort((a, b) => a.startsAt.localeCompare(b.startsAt));
const times = [...new Set(shows.map((s) => s.startsAt.slice(11, 16)))];
const cinemas = [...new Set(shows.map((s) => `${s.cinema} / ${s.room}`))];
const days = [...new Set(shows.map((s) => s.startsAt.slice(0, 10)))];
console.log(
  JSON.stringify(
    {
      title: movie.title,
      count: shows.length,
      first: shows[0]?.startsAt,
      last: shows[shows.length - 1]?.startsAt,
      days: days.length,
      dayList: days,
      times,
      cinemas,
    },
    null,
    2,
  ),
);
process.exit(0);
