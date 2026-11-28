# PIXELENGINEERING website

**Real engineering, explained in 8-bit.** The lobby site for the PIXELENGINEERING channel:
[YouTube](https://www.youtube.com/@officialpixelengineering) ·
[Instagram](https://www.instagram.com/officialpixelengineering/) ·
[TikTok](https://www.tiktok.com/@officialpixelengineering)

## What's in here

| Path | What it is |
|---|---|
| `index.html` | The finished site. This is the file the host serves. It's built automatically, so don't edit it by hand |
| `src/index.src.html` | The editable source: layout, styles and all the interactive code |
| `src/assets/` | The pixel-art images (scene, icon, engine, pump, cartridge icons) |
| `src/build.py` | Inlines the images into the source and writes `index.html` |
| `src/art/` | Python scripts that generate the pixel art |

## Updating the site

1. Edit `src/index.src.html`. Links, email and the donate URL are in the `CONFIG` block at the top of the script.
2. Run `python3 src/build.py`.
3. Commit and push. The host (Netlify / Cloudflare Pages) redeploys automatically.

## Notes

- The job board uses Claude's artifact database when the site is viewed on claude.ai. Anywhere else it shows a read-only "offline" note until a database (e.g. Supabase) is connected.
- Fonts: Silkscreen + VT323 from Google Fonts.
