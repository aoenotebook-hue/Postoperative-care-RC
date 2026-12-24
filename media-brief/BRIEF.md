# Media brief for Antigravity / Gemini

You are making photorealistic pictures and short videos for a patient app about
recovery after rotator cuff repair, and for the clinic's website. Real patients copy what they see, so a wrong
movement or the wrong arm can hurt someone. When unsure, stop and ask the owner,
who is the surgeon.

## Rules that never change

1. **No extra cost.** Use only what the owner's Google AI Pro plan includes.
   Never create or use an API key, buy or top up credits, start a trial, or turn
   on billing. If you reach a limit, save what you have, say which item is next,
   and stop until another day.
2. **Do only the batch the owner names.** Then stop.
3. **The operated arm is always the patient's LEFT arm.** Watch for mirrored
   pictures. Remake them; never flip them, because flipping also moves the sling.
4. **Landscape 16:9, always.** No text, labels or arrows in the picture.
5. **Invented people only.** Do not copy a real person's face.
6. Leave any Google AI watermark as it is.
7. Do not touch `index.html`, `images/`, `videos/` or any other app file.

## Folders

Work in `~/Desktop/rc-media/`, outside the repository:

```
rc-media/refs/     ref_patient.png  ref_therapist.png  ref_anatomy.png
rc-media/stills/   <id>.png
rc-media/clips/    <id>.mp4
```

File names must match the `id` in `media-brief/shots.json` exactly.

## Before you start

Tell the owner which tools you have for (a) pictures and (b) video, and whether
each is covered by the AI Pro plan. If you cannot make video yourself, make the
pictures, then hand the video prompts to the owner to run in the Gemini app or
Flow with the approved picture as the starting frame.

## Order of work

1. **Reference pictures** (first batch only). Use the descriptions under
   `styles` in `shots.json`.
   - `ref_patient.png`: THE PATIENT standing, full body, front view, plain pale
     background, arms relaxed, no sling.
   - `ref_therapist.png`: THE THERAPIST, same framing.
   - `ref_anatomy.png`: THE ANATOMY VIEW, healthy shoulder.

   Show them to the owner. **Wait for approval before continuing.**
2. **Pictures.** For each item in the batch, use its prompt in
   `media-brief/PROMPTS.md` and attach the reference pictures it names.
3. **Check each picture** against its `must_show` and `never_show` lists. Also
   check: left arm, five fingers per hand, same face and clothes, same room.
   Remake it if anything fails, up to 3 tries, then ask the owner.
4. **Show the batch's pictures to the owner. Wait for approval** before spending
   the daily video allowance.
5. **Videos.** Start each one from its approved picture. Ask for 10 seconds; if
   the tool's maximum is shorter, use the longest it offers. No sound is needed.
   Watch the whole clip and apply the same checks. Remake it if a hand melts,
   the face changes, or the movement differs from the prompt.
6. Run `bash media-brief/check.sh <batch number>`.

## Batches

| Batch | Items |
|---|---|
| 1 trial | reference pictures, `p1_1`, `sling_wear`, `anat_repair` |
| 2 exercises | **first** `p1_4`, `p2_3`, `p4_4` (the app has no correct clip for these); then `pre_3`, `p1_2`, `p1_3`, `p2_1`, `p2_2`, `p2_4`, `p3_3`, `p4_3` |
| 3 care and sleep | `dressing`, `pain_swelling`, `activity_precautions`, `sleep_position`, `side_sleeping` |
| 4 anatomy | `anat_tear`, `anat_healing`, `anat_sling`, `anat_no_lift`, `res-rotator-cuff-anatomy` (picture only) |

## Handing over

Push the approved files to a temporary branch called `media-inbox`. Never merge
it and never open a pull request from it. Use a separate worktree so the owner's
checkout is left alone:

```bash
git fetch origin
git worktree add ../rc-inbox media-inbox 2>/dev/null \
  || git worktree add ../rc-inbox -b media-inbox origin/main
mkdir -p ../rc-inbox/inbox
cp -R ~/Desktop/rc-media/stills ~/Desktop/rc-media/clips ~/Desktop/rc-media/refs ../rc-inbox/inbox/
cd ../rc-inbox && git add inbox && git commit -m "Media batch <number>" && git push -u origin media-inbox
```

GitHub refuses files over 100 MB. Then tell the owner: "Batch <number> is pushed."

## Cleaning up the Mac (only after the last batch is live)

List these with their sizes, show the owner, and delete **only what they confirm**:

- `~/Desktop/rc-media/` and the `rc-inbox` worktree (`git worktree remove`)
- old app media left in Downloads or on the Desktop

Do not delete anything else, and never empty the Trash yourself.
