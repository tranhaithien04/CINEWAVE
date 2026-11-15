import "dotenv/config";
import { connectMongo } from "../src/db/mongo.ts";
import { ensureSampleShowtimesForNowShowing, listMovies } from "../src/helpers/catalog-store.ts";
import { syncCatalog } from "../src/services/movie-import.service.ts";

await connectMongo();

console.log("→ Đồng bộ phim đang chiếu (TMDB now_playing)…");
const sync = await syncCatalog({
  source: "now_playing",
  rating: "T13",
  limit: 16,
  region: "VN",
  ensureShowtimes: true,
});

console.log(
  JSON.stringify(
    {
      source: sync.source,
      region: sync.region,
      scanned: sync.scanned,
      imported: sync.imported.map((m) => m.title),
      skipped: sync.skipped,
      failed: sync.failed,
    },
    null,
    2,
  ),
);

console.log("→ Tạo/bù suất đa dạng cho 14 ngày tới (mọi phim đang chiếu)…");
const filled = await ensureSampleShowtimesForNowShowing();
const movies = (await listMovies()).filter((m) => m.nowShowing);

console.log(
  JSON.stringify(
    {
      nowShowingMovies: movies.length,
      moviesWithNewSlots: filled.moviesFilled,
      showtimesCreated: filled.showtimesCreated,
      titles: movies.map((m) => m.title),
    },
    null,
    2,
  ),
);

process.exit(0);
