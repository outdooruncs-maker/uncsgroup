# Access test, scheduled task, Fri 2027-01-01 (started 18:57 Pacific)

## fetch_papers.py 2027-01-01
```
outdoor: full clone already present, left as is
fun: full clone already present, left as is
sports: full clone already present, left as is
finance: full clone already present, left as is
news: full clone already present, left as is
game: full clone already present, left as is
drip: full clone already present, left as is
fashion: full clone already present, left as is
casa: full clone already present, left as is
```
All ten repos were already checked out when the session started, so the script did no cloning or refreshing.
Separate check: `git ls-remote` read main on all nine paper repos without an error. Eight checkouts matched
main; dripunc's was behind (local 1cd21748, main f696c54d).

## Browsers (mcp__claude-in-chrome__list_connected_browsers: available)
- "Browser 1", Windows, deviceId 24b0ddf3-56d2-4bb7-b69a-c5c053574267 (the id CLAUDE.md lists for DT_Omnibook)
- "Browser 2", Windows, deviceId 1d20dc55-d4c1-4f16-82b6-c92336762425 (the id CLAUDE.md lists for FalconNW-Arc)

None was selected or opened.

## Agent tool
yes

## Test 2: no computer required
Fri 2027-01-01, fired 19:16 Pacific.

- Tool search (run several times):
  - mcp__claude-in-chrome__list_connected_browsers: NOT available
  - mcp__claude-in-chrome__file_upload: NOT available
  - mcp__claude-in-chrome__browser_batch: NOT available
- Browsers: could not be listed, since the tool is missing. None was opened.
- Paper repos checked out next to uncsgroup: all nine (outdoor-unc, fununc, sportsunc, newsunc, gameunc,
  financeunc, dripunc, fashionaunt, casaaunt).
- Result: a run without "Require this computer" had no Chrome tools, so it could not post.
