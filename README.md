# THE SERVER THAT DOESN'T EXIST

A six-episode Roblox animated series.

| Folder | What it is for |
|---|---|
| characters | The ONE official copy of Ethan, Noah, Mia and the Admin |
| environments | The ONE official copy of every background |
| episodes | One folder per episode: script, shot list, scene file |
| continuity | The series memory and the consistency rules |
| tools | Scripts that check the art and build each episode |

## Order of work
1. Add the character pictures (characters/README.md).
2. Fill in each character profile, then lock the pictures.
3. Add backgrounds (environments/README.md).
4. Write one episode at a time.
5. Check, build, preview. Render only when you are happy.

## Commands (your assistant can run these for you)
    node tools/check.mjs              check that nothing locked has changed
    node tools/lock.mjs               approve the current pictures
    node tools/build.mjs episode-01   make a HyperFrames project in build/
