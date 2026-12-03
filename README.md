# news-image-20261203

[![competition](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/toirant/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/toirant/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

Sum up 3 December's world news in one image — entry for the
[news-image-20261203](https://make.fun/bounty/news-image-20261203) bounty on
[make.fun](https://make.fun).

## The image

A newspaper front page, "THE WORLD IN ONE DAY — THURSDAY 3 DECEMBER
2026", drawn entirely in code. It covers the day's news as reported up
to about 03:00 UTC on 3 December 2026 (a day-so-far edition — the image
was built while the day was still young, and says so on its face):

- **U.S. Politics — Epstein files bill passes.** The U.S. Senate votes
  to let states and victims sue for the Epstein files; the bill goes to
  President Trump.
- **Syria — U.S. aid cleared.** Trump authorises U.S. military
  assistance to Syria, a step towards normalising ties with Damascus.
- **China–North Korea — Xi and Kim tighten ties.** The two countries
  agree to deepen cooperation after Kim's first state visit to Beijing
  in 15 years.
- **Migration — hundreds feared dead at sea.** A migrant boat incident
  off Mauritania; Senegal asks TikTok to take down migrant-boat videos.
- **Los Angeles — wildlife crossing opens.** An enormous wildlife
  crossing over the 101 freeway opens, reconnecting split habitats.
- **Weather — storms flood Southern California.** Extreme rainfall
  brings floods and mudslides as a winter storm moves in.
- **Also today.** Haiti opens a new public hospital; Israel's new
  coalition is in doubt; Gukesh draws Game 7 of the World Chess
  Championship; Australia beat England by 33 runs; 41 elephants die of
  suspected thirst in Botswana.

## How it runs

`main.py` (Python 3, standard library only) draws the 1024×1024 PNG in
code — a small raster canvas, a 5×7 bitmap font and a hand-rolled PNG
encoder — and writes it to `$MAKEFUN_OUTPUT_DIR/entry.png` (default
`/output/entry.png`). No network, no randomness, no clock: two runs
write byte-identical output (22,590 bytes, under the 1 MiB cap).

## License

MIT — see [LICENSE](LICENSE).
