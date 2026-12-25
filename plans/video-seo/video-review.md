# Video SEO plan: Ifada Solar Shorts

Status: draft. Evidence collected 2026-12-25. Nothing has been implemented.

## Summary

The YouTube channel already has the videos. The gap is that no page on this site shows them.
Publish one watch page per selected Short, starting with four, on whichever domain is the official one.

## Decision needed first

**Which site hosts the watch pages?**

| Option | For | Against |
|---|---|---|
| `ifadasolar.com` (recommended) | It is the address shown in the videos and their descriptions; it already has robots.txt and a sitemap | Its code is not in this repository |
| `mahdihasan1143.github.io/mahdi` (this repo) | Can be built here now | Competes with the official domain; a robots.txt under `/mahdi/` is not read by crawlers, so sitemaps must be submitted in Search Console |

## What was found

| Area | Evidence |
|---|---|
| This site | Three live pages, identical to the repo. No video, VideoObject, canonical tags or Open Graph tags; `robots.txt` and `sitemap.xml` return 404 under `/mahdi/` |
| This site's channel link | All three pages link to YouTube, but no individual video |
| ifadasolar.com home page | Embeds Facebook reels |
| YouTube | `@IfadaElectronics`, 31 Shorts seen on the Shorts tab; oEmbed responds for all 31 |

## First four videos

Chosen for product fit and, where shown, a 9:16 frame. View counts are approximate, from the Shorts tab.

| Video | Subject | Published (UTC) | Views | Proposed page |
|---|---|---|---|---|
| [WsT57BrETQg](https://www.youtube.com/shorts/WsT57BrETQg) | Smart solar street light | 2025-06-23T04:00:23Z | 29,000 | `videos/solar-street-light.html` |
| [nxvkz3UeZxI](https://www.youtube.com/shorts/nxvkz3UeZxI) | Submersible pump, 370/750/900W | 2026-10-29T12:08:23Z | 2,700 | `videos/solar-submersible-pump.html` |
| [MeeTES0n56U](https://www.youtube.com/shorts/MeeTES0n56U) | 15 street lights, Panchbaria, Chattogram | 2025-07-21T03:34:42Z | 2,100 | `videos/chattogram-street-lights.html` |
| [5cca04ckodM](https://www.youtube.com/shorts/5cca04ckodM) | All-in-one street light, 100W and 150W | 2025-08-09T03:40:38Z | 1,900 | `videos/all-in-one-100w-150w.html` |

The first two have 1080x1920 thumbnails. MeeTES0n56U is 720x900 and 5cca04ckodM is 1080x1080, so confirm their real frame size before setting the player's aspect ratio.

## Watch page specification

- One video is the main content, near the top. Google treats a product page with a supporting video as a normal page, not a watch page.
- Put a standard `<iframe>` to `https://www.youtube.com/embed/ID` in the HTML. Do not require a click to create it.
- Unique title, H1, description and canonical URL per page. Bangla copy with `lang="bn"`, reviewed by a Bangla speaker.
- Below the player: short summary, transcript, matching product, WhatsApp button.
- A `videos/index.html` listing page, linked from the main navigation. Link each video from its matching product card.
- Embedding may lead Google to show the YouTube page, this page, or both.

### Structured data

Required: `name`, `thumbnailUrl`, `uploadDate`. Every value must match what the page shows.

```json
{
  "@context": "https://schema.org",
  "@type": "VideoObject",
  "name": "<visible page title>",
  "description": "<visible summary>",
  "thumbnailUrl": ["https://i.ytimg.com/vi/WsT57BrETQg/maxresdefault.jpg"],
  "uploadDate": "2025-06-23T04:00:23Z",
  "embedUrl": "https://www.youtube.com/embed/WsT57BrETQg"
}
```

Add `duration` once the owner confirms it. Key Moments markup needs a video of at least 30 seconds, so skip it for 15-30 second promos.

### Video sitemap

Each entry needs `thumbnail_loc`, `title`, `description` and `player_loc` (the YouTube embed URL).

## New promo videos

- 9:16, 1080x1920, 15-30 seconds, one product and one claim each.
- Show the product working in the first two seconds. Avoid the full-screen warranty badge that covers several current thumbnails.
- Keep phone number and web address inside the frame; both are cropped in some current thumbnails.
- Upload Bangla captions with each video. Use a specific title: product, wattage, place.

## Transcript map

| Video | Captions | Page destination |
|---|---|---|
| All four | Not verified; YouTube did not return watch-page details to the checking environment | Transcript section on each proposed page |

Do not publish a machine transcript without a Bangla speaker checking it.

## Fix before promoting the site

- The project README says the statistics are placeholders, and they are live. Replace or remove them. Confirm that the testimonials are real too.
- Phone numbers differ: recent video descriptions lead with 01894839035; the site's WhatsApp link uses 01963920520.
- Street light warranty differs: "2-3 years" on the site, "3 years" in the videos.

## Build order

1. Owner chooses the host and supplies durations, captions and corrected facts.
2. Build the four watch pages, the listing page, structured data and sitemap.
3. Test with Rich Results Test, on mobile, and with the rendered HTML in URL Inspection.
4. Submit the sitemap in Search Console. Review the video indexing report after 28 days.
5. Add more Shorts only if those pages get indexed.

Rollback: remove the `videos/` folder, navigation links and sitemap entries.

## Limits

- Indexing and video results are not guaranteed by any of this.
- No Search Console or YouTube Studio data was available. Durations and captions are unverified.
- Google's documentation, as read, gives no separate rules for vertical video.

## Sources

- [Google video best practices](https://developers.google.com/search/docs/appearance/video)
- [VideoObject structured data](https://developers.google.com/search/docs/appearance/structured-data/video)
- [Video sitemaps](https://developers.google.com/search/docs/crawling-indexing/sitemaps/video-sitemaps)
- [Channel](https://www.youtube.com/@IfadaElectronics)
