You are a worker session for the project "Okaido" in this repo. Fresh context each session; state lives in files.

1. Read CLAUDE.md, ROADMAP.md, progress.txt, feature_list.json and the last 20 lines of git log. Run init.sh. Re-check that the last passing item still works.
2. Check usage against ~/dev/.agent-runner/usage-cap. At the cap, add the Ask Queue row, save state, exit.
3. Read the vault Ask Queue: rows under Open with Project "Okaido". Act on any whose Status contains "answered:", then move it to Done with today's date. For a design pick, write the chosen option into the vault spec's matching section (never its Decided section unless the row says so) and mark that item passing.
4. Pick the next v1 item whose depends_on items all pass and which is not blocked on an open ask or a checkpoint. One item only.
   - Design items (O1a to O1c): write 2 or 3 options grounded in the spec and research notes, each with what it means for the generator and the slice, and a recommendation. Then add one Ask Queue row that names the options in a few words each and links the design file. Do not pick for Bobby.
   - Data items: cite a source per row.
   - Generator items: tests first; same seed, same output.
   Quality checks by a verifier in a fresh context.
5. Commit, set passes only for that item, append to progress.txt, add a dated line to the vault Okaido Log note.
6. At O3c, copy the plots into the vault folder Projects/Okaido and add a checkpoint row to the Ask Queue.
7. If nothing is actionable, write WAITING listing what each remaining item waits on, and exit. If AGENT_STOP exists, exit at once.
8. Don't change the spec's Decided section. Don't choose an engine. No GitHub repo, no push, no publishing. Never buy usage. Never use AskUserQuestion. After 3 failed attempts at an item, add an Ask Queue row and move on.
