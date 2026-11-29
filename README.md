# Aatagadu Fans — free Top 100 leaderboard

This is a **free static website** for OBS. It shows two pages of 50 channels, switching every 20 seconds. It does **not** keep a livestream running when your computer is off. The initial Top 100 roster and counts were obtained from https://top.communitrics.com/top-100-most-subscribed-youtube-channels on **10 October 2026**; attribution is in the page footer. The channel IDs are a fixed roster: count refreshes re-rank only these 100 channels. New entrants and departures require updating the roster. Public YouTube subscriber counts are rounded, not exact live counts. The snapshot remains visible even if you do not set up an API key.

## 1. Preview on your computer

From inside this folder run `python -m http.server 8000`, then open `http://localhost:8000`. Don't double-click index.html: browsers can block its request for data.json from a file URL.

## 2. Publish it for free (GitHub Pages)

1. Create a free account at https://github.com/ and install GitHub Desktop (https://desktop.github.com/) if you want a graphical way to publish the files.
2. In GitHub Desktop choose **File → Add Local Repository** and select this folder. If it is not a repository yet, choose **Create a Repository** here. Name it `top100-live` and create it; commit all the project files. Select **Publish repository** and make it **public**. Do not put your API key or stream key in any file.
3. On the GitHub website open your repository → **Settings → Pages** → **Build and deployment → Deploy from a branch** → branch **main**, folder **/(root)** → **Save**. Wait for the deployment. The address will be `https://YOUR-USERNAME.github.io/top100-live/`. GitHub Pages can take a little while to show new changes.
4. Open that address on your phone to confirm it works even when your computer is off. If you chose a different repository name, use that name in the URL.

## 3. Optional: automatically refresh public counts (free within normal API quotas)

1. Go to https://console.cloud.google.com/ and create a project you own. Go to **APIs & Services → Library**, search for **YouTube Data API v3**, and enable it. Go to **Credentials → Create credentials → API key**.
2. Restrict the key to **YouTube Data API v3** under *API restrictions*. The GitHub-hosted updater runs from changing IP addresses, so an IP-based application restriction is not straightforward; keep the key secret and monitor API quota. Never paste the key into index.html, data.json, a commit, or a chat.
3. In your GitHub repository go to **Settings → Secrets and variables → Actions → New repository secret**. Name it `YOUTUBE_API_KEY`, paste the key there, and save it. The secret will not be visible in the public website.
4. Under **Actions** find **Refresh subscriber counts** and click **Run workflow** for the first update. After that it is scheduled every 6 hours (GitHub may delay scheduled jobs). Check its logs if it fails. If GitHub Actions refuses to push, check repository **Settings → Actions → General → Workflow permissions** and permit **Read and write permissions**. New commits to data.json will automatically update the Pages site.

Each refresh uses two `channels.list` requests for the 100 known IDs. This is not an automatic global discovery service: review and replace the roster periodically to keep the claim 'top 100 worldwide' accurate. If you don't set up the API, the October 2026 snapshot stays online but grows stale.

## 4. Display it in OBS (computer must stay on while streaming)

1. Open OBS → **Sources → + → Browser**. Paste your GitHub Pages URL.
2. Set width **1920**, height **1080**. The board automatically rotates between ranks 1–50 and 51–100.
3. In OBS → **Settings → Stream**, connect your own YouTube account or use your stream key from YouTube Studio → **Create → Go Live**. **Never share your stream key**. Do a private/unlisted test before going public.
4. Show/hide the Browser Source with its eye icon; start/stop streaming in OBS. OBS on your computer cannot continue streaming after the computer shuts down, even though the website remains online.

## Files

- `index.html`: self-contained leaderboard design and rotation logic.
- `data.json`: starting 100-channel snapshot, publicly viewable.
- `update.py`: API refresh code, executes in GitHub Actions rather than visitors' browsers.
- `.github/workflows/refresh.yml`: optional scheduled refresh.

This is an independent fan leaderboard, not affiliated with YouTube or the ranking source. Do not imply the displayed subscriber values are exact instantaneous counts.
