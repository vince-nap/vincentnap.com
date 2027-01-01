# vincentnap.com

A stream of consciousness by Vincent Nap. Everything goes on the main page, newest first. Passages that
turn out to belong together are cut from it and gathered on a second page.

```
what Vincent writes                     what is served
content/stream/*.txt  ─┐
                       ├─ tools/build.py ─►  site/index.html          the stream
content/scraps.toml   ─┘                     site/scraps/index.html   the scraps, by category
                                             site/feed.xml            the stream as a feed
```

- **Time orders the stream.** The ink is blue when a text is new and dries to black over two months
  (`site/ink.js`). The white between two texts grows with the time between them.
- **Meaning orders the scraps.** That page is blotting paper: it took up some of the ink. The diagram
  shows from where in the stream each category was cut. Passages from one text are shown as one
  quotation; each "…" leads to the place in the stream where it goes on.
- A scrap has to match the stream word for word, or the build stops.

No dependencies, no trackers, nothing from other servers. To see it locally:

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

The previous site, with the face, the CV, the projects and the theses, is complete on the branch
`shelf/2026-detroit`, its own README included. To bring it back, point Render at that branch: the
service → Settings → Branch, then deploy.
