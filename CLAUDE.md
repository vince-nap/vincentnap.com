# vincentnap.com

Vincent's stream of consciousness. Vincent pastes writing into a Claude Code conversation and it
goes on the main page, all of it. As the stream grows, Claude cuts passages ("scraps") from it and
gathers them in categories that seem to be there. README.md explains the site itself.

Work on `main`. `site/` is what is served; its HTML is built, so never edit that by hand.

## When Vincent pastes writing

Publish it at once, without asking, exactly as it is: no corrections, no title, no trimming, typos
included. One paste is one entry, however long it is. If a slip seems to change the meaning, publish
first and mention it afterwards.

Stop and ask, in one line, only when:

- it may be a message to Claude (a question, an instruction, a remark about the site) and not writing;
- it holds something that cannot be taken back once it is public: a password or key, an address or
  phone number, someone else's private affairs, something confidential from work;
- it is clearly someone else's text and does not say whose.

The steps:

1. The name is the time in Amsterdam and the language: `TZ=Europe/Amsterdam date +%Y-%m-%d-%H%M`
   gives `content/stream/2027-01-31-0914.en.txt` (or `.nl.txt`). If that minute is taken, use the next.
2. Write the file with the Write tool, not through the shell, so nothing in the text is interpreted.
   Keep line breaks and blank lines. Only lines that were hard-wrapped by another program may be joined.
   Do not retype more than a few lines, because typos get mended without anyone noticing. Copy the
   message from the session's log (`~/.claude/projects/*/*.jsonl`, which also has the time it was sent)
   with a few lines of Python, and check that the file is the same as what was sent.
3. Look for scraps (below).
4. `python3 tools/build.py`, commit (`Stream: 2027-01-31-0914`), push to `main`, `tools/deploy.sh`.
   A push alone does not update the site.
5. Reply in a line or two: that it is live, the link (`https://vincentnap.com/#2027-01-31-0914`), and
   what was cut from it and why, if anything was.

To change or withdraw an entry, edit or delete its file and do step 4. The build stops if a scrap
still quotes what is gone. Git keeps old versions: if something was withdrawn because it should not
be public, say that it is still in the history.

## Scraps

Reread the whole stream after each new entry and see whether a thought has come back. The format of
`content/scraps.toml` is at the top of `tools/build.py`.

- No category before its thought has returned: at least three passages, each of which takes it further.
  One long entry can be enough; Vincent asked for that with the first essay. Until then, leave it. Most
  writing stays in the stream only.
- Cut sections, not crumbs, and no more of them than the thought needs. Passages from one entry are shown
  as one quotation, with "…" where text was left out, so they should read on from one to the next.
- Categories are found, not imposed. Name them in Vincent's own words where that is possible, in lower
  case, as they would read in "Scraps on doubt and money". Rename, merge, split or drop them when the
  writing outgrows them; they are only ever how it seems for now.
- A scrap is a passage word for word, from a clause to a few sentences, that can stand by itself.
  Never reword one, and never add a summary or comment to the site.
- Say in the conversation what was cut and why it seems to belong together, so Vincent can disagree.

## Design

On the stream only time gives order: the ink dries from blue to black with age, and white space
between entries is silence, so do not use either for anything else. On the scraps meaning gives
order, and the margins trade places. Nothing on the site is in Vincent's voice except what Vincent
wrote.
