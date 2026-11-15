import "dotenv/config";
import { connectMongo } from "../src/db/mongo.ts";
import {
  ensureShowtimesForNextWeek,
  listMovies,
  listShowtimesByMovieSlug,
} from "../src/helpers/catalog-store.ts";

await connectMongo();
const movies = (await listMovies()).filter((m) => m.nowShowing).slice(0, 5);
for (const m of movies) {
  const before = await listShowtimesByMovieSlug(m.slug);
  const created = await ensureShowtimesForNextWeek(m.slug);
  const after = await listShowtimesByMovieSlug(m.slug);
  console.log(
    JSON.stringify({
      title: m.title,
      before: before.length,
      created: created.length,
      after: after.length,
      sampleNew: created.slice(0, 3).map((s) => ({
        startsAt: s.startsAt,
        cinema: s.cinema,
        room: s.room,
        price: s.priceBase,
      })),
    }),
  );
}
process.exit(0);
