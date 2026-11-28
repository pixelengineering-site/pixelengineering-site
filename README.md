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

## Job board database (Supabase)

1. Create a free Supabase project, open **SQL Editor**, paste `supabase/setup.sql` and run it.
2. **Authentication → Sign In / Providers:** turn on **Allow anonymous sign-ins** (fans vote without an account).
3. **Authentication → Users → Add user:** create the owner login for `officialpixelengineering@gmail.com` with a password (tick auto-confirm).
4. Copy the **Project URL** and the **publishable / anon key** into `supabaseUrl` / `supabaseKey` in the `CONFIG` block, rebuild and push. Never put the `service_role` / secret key in the site.
5. On the site, **Workshop login** (footer) lets the owner approve pitches and stamp jobs as built.

Rules enforced by the database: 3 bolts per visitor, 5 pitches per visitor per day, no links in pitches, only the owner can change jobs or read pitches. Marking a job built freezes its bolt count and hands the bolts back to voters.

Without Supabase details the board falls back to Claude's artifact database (on claude.ai) or a read-only "offline" note.
- Fonts: Silkscreen + VT323 from Google Fonts.
