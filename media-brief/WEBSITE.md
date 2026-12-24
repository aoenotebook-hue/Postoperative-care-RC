# Reusing the new media on the Easyortho website

Website: **easybone.org**, repository `aoenotebook-hue/rueortho`. (Its own notes
say `easyortho.org` was dropped on 2026-09-24 and must not be used.)

Every picture and clip is made once and used in both places, so there is no
extra Gemini use. They contain no text, so the same file suits the Thai and the
English page. Bring a clip across only after the surgeon has approved it for
the app.

## Replace what the cuff article already shows

Page: `conditions/rotator-cuff-tear` (Thai and English)

| New file | Replaces in `public/media/rotator-cuff-tear/` |
|---|---|
| `p1_1` | `pendulum.mp4` |
| `p1_2` | `wrist-and-elbow.mp4` |
| `p1_3` | `grip-pump.mp4` |
| `p1_4` | `passive-forward-elevation.mp4` (rewrite the description: a therapist now lifts the arm) |
| `p2_1` | `stick-assisted-elevation.mp4` and its picture |
| `p2_2` | `wall-crawl.mp4` |
| `p2_4` | `scapular-squeeze.mp4` |
| `sling_wear` | `sling-wear.mp4` |
| `pain_swelling` | `ice.mp4` |
| `activity_precautions` | `activity-precautions.mp4` |
| `dressing` | `getting-dressed.mp4`. **Not `pre_3`**, which the importer uses today: the new `pre_3` shows shirts being set out, not a man getting dressed |
| `sleep_position`, `side_sleeping` | the two sleep pictures, now with clips |

## Add to the cuff article

| New file | Where |
|---|---|
| `anat_tear` | "What it is", beside the anatomy picture |
| `anat_repair` | "Surgery" |
| `anat_healing`, `anat_no_lift` | "Why the early weeks are strict" |
| `anat_sling` | next to wearing the sling |
| `p2_3` | "Weeks 6–12" |
| `p3_3`, `p4_3`, `p4_4` | "Months 3–6 and beyond", only if the article text names the exercise |

## Other pages

`conditions/shoulder-pain` has three exercise cards that match: `p1_1`
(pendulum), `p2_2` (finger walk up the wall), `p2_4` (shoulder blade squeeze).

Leave the frozen shoulder article alone. It has its own clips for a different
condition and different limits.

## Website rules to follow

- Change the Thai and English pages together. Every `<Video>` needs a
  `description` that matches the new clip.
- Update `scripts/import-app-media.mjs`, cut new posters with
  `scripts/make-video-posters.mjs`, update `src/lib/video-posters.ts` and
  record each file in `docs/IMAGE-SOURCES.md`.
- No credit line under each picture.
- `npm run check`, `npm run lint:content`, `npm run build` and
  `npm run lint:anchors` must pass.
- Remove files that no page uses any more.
