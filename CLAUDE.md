# vincentnap.com

Vincent's stream of consciousness. Vincent pastes writing into a Claude Code conversation and it
goes on the main page, all of it. As the stream grows, Claude cuts passages ("scraps") from it and
gathers them under the topics that seem to be there, each with a page of its own, listed under the
dropdown "Topics". README.md explains the site itself.

Work on `main`. `site/` is what is served; its HTML is built, so never edit that by hand.

## When Vincent pastes writing

Publish it at once, without asking, in Vincent's own words: no title, no trimming, no better sentences.
Only what is plainly a slip of the keys is mended, because Vincent asked for that on 1 January 2027: a
misspelled word, a missing apostrophe, a word that fell out, is there twice or changed places. Style,
punctuation, and sentences that could be mended in more than one way stay as they are; publish first
and mention those afterwards. One paste is one entry, however long it is.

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
3. Mend the slips, each with an exact replacement that occurs once, and look at the list of changed
   words: nothing else may differ from what was sent. A spelling checker finds the misspelled words
   (`apt-get install hunspell hunspell-en-gb hunspell-nl`), only reading finds "the both suffer".
4. Look for scraps (below).
5. `python3 tools/build.py`, commit (`Stream: 2027-01-31-0914`), push to `main`, `tools/deploy.sh`.
   A push alone does not update the site.
6. Reply in a few lines: that it is live, the link (`https://vincentnap.com/#2027-01-31-0914`), which
   words were mended, and what was cut from it and why, if anything was.

To change or withdraw an entry, edit or delete its file and do step 5. The build stops if a scrap
still quotes what is gone. Git keeps old versions: if something was withdrawn because it should not
be public, say that it is still in the history.

## Scraps and topics

Reread the whole stream after each new entry and see whether a thought has come back. The format of
`content/scraps.toml` is at the top of `tools/build.py`.

- The topics keep track of what Vincent writes about. What an entry mainly argues should be found under
  one of them: if it is not, that is the first new topic to consider.
- No topic before its thought has returned: at least three passages, each of which takes it further.
  One long entry can be enough; Vincent asked for that with the first essay. Until then, leave it. Most
  writing stays in the stream only.
- Cut sections, not crumbs, and no more of them than the thought needs. Passages from one entry are shown
  as one quotation, with "…" where text was left out, so they should read on from one to the next.
- Topics are found, not imposed. Name them in Vincent's own words where that is possible, in one to
  three words, in lower case; the list gets its capitals from the build. Rename, merge, split or drop them
  when the writing outgrows them; they are only ever how it seems for now.
- A passage may be under two topics, if it is exactly the same passage in both.
- A scrap is a passage word for word, from a clause to a few sentences, that can stand by itself.
  Never reword one, and never add a summary or comment to the site.
- Say in the conversation what was cut and why it seems to belong together, so Vincent can disagree.

## Design

What Vincent asked for on 1 January 2027, in this order: the feel of a mainstream website; black text on
white in Times New Roman, justified so that it fills; red details; the stream kept as a feature; at the
left top an actual Roman bust of Marcus Aurelius, a photograph; no name on the page (it is only in the
title of the browser tab and, for those who cannot see the bust, in its description); all of it more
humble; the topics under a dropdown; a more elegant word for the stream, which is now called Meander.

Humble means that nothing is larger, heavier or redder than it has to be: a small bust, type of an ordinary
size, headings a third larger than the text, hairlines, no filled shapes, no effects. Before adding
something, see whether the page can do without it. A bust four times as wide, red tabs, a large red initial
and a picture of the lines from the stream to its topics have been there and went for this reason.

Red is for what is about the text (where you are, dates, topics, the line under a passage that is also
elsewhere), never for the text itself. Everything shares the two edges of one column; only a wide screen has
the names of the topics in the margin right of it. The page is white on every device, so there is no dark
version. Nothing on the site is in Vincent's voice except what Vincent wrote.
