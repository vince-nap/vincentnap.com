# vincentnap.com

A stream of consciousness by Vincent Nap. Everything goes on the main page, newest first. Passages that
turn out to belong together are gathered under a topic, and the topics are under a dropdown.

```
what Vincent writes                     what is served
content/stream/*.txt  ─┐
                       ├─ tools/build.py ─►  site/index.html             the stream
content/scraps.toml   ─┘                     site/on/<topic>/            a page per topic
                                             site/feed.xml               the stream as a feed
```

- **The stream** is called Meander on the site (`STREAM` in `tools/build.py`), after the winding river
  Maeander, which reached the sea near Miletus, the city of Thales. A thin red line under a passage says
  that it also stands under a topic, and leads there. On a wide screen the margin says which.
- **A topic.** Passages from one text are shown as one quotation; each "…" leads to the place in the stream
  where it goes on. A passage has to match the stream word for word, or the build stops.
- **The dropdown** is a plain `<details>` and needs no script. While it is open, the word "Topics" has an
  invisible sheet as large as the window, so a click anywhere else closes it.
- **The look.** Black on white in Times New Roman, set in full lines, and nothing larger than it has to be,
  with red for what is about the text: where you are, dates, topics. Devices without Times New Roman get
  Tinos, which has the same widths.
- **The bust** is Marcus Aurelius, Roman, AD 161–180, in the Metropolitan Museum in New York. It was cut out
  of a [photograph by Steerpike](https://commons.wikimedia.org/wiki/File:Marcus_Aurelius_Metropolitan_Museum.png)
  that is in the public domain, and got a little more light and less of the yellow. `site/aurelius.webp` is
  the bust; `icon.png` (browser tab), `touch.png` (home screen) and `card.png` (shared links) are from the
  same photograph.

No scripts, no dependencies, no trackers, nothing from other servers. To see it locally:

```sh
python3 tools/build.py && python3 -m http.server 8000 -d site
```

`CLAUDE.md` says how a pasted text gets onto the site.

## Hosting

```
GitHub (main) ── tools/deploy.sh ──► Render (static site, serves site/) ──► vincentnap.com ◄── DNS at Versio
```

Render does not hear about pushes to this repository, which is why `tools/deploy.sh` asks for the
deploy. It has Render clear its cache as well: without that, files taken out of `site/` stay online at
their old address. Most likely Render's GitHub app was never given this repository and reads it only because it is
public. So before making it private, add it under GitHub → Settings → Applications → Render →
Configure; otherwise deploys will stop.

## The shelf

Earlier sites, each complete on a branch of its own:

- `shelf/2026-detroit`: the face, the CV, the projects and the theses.
- `shelf/2027-blotter`: this site on its first day, in blue ink that dried to black, its topics on
  pink blotting paper.

The present look began louder: with the name in large letters around a drawn bust (commit `8220e54`), then
with the photograph large in the margin, red tabs, and a picture of the lines that run from the stream to
its topics (commit `45dda7b`).

To bring one back, point Render at that branch: the service → Settings → Branch, then deploy.
