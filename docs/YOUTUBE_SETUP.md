# Automatic YouTube upload (optional, free, ~10 minutes)

You only need this if you want the studio to upload for you. Otherwise just download the video from
the Release page and upload it yourself in YouTube Studio (paste `description.txt`).

No credit card is needed for any step. Google may show "billing" pages — you can ignore them;
the YouTube Data API is free.

## A. Create your free Google "app"
1. Open **console.cloud.google.com** and sign in with the Google account that owns your channel.
2. Top bar → project picker → **New project** → name it `my-studio` → **Create**. Make sure it is selected.
3. Search bar → type **YouTube Data API v3** → open it → **Enable**.
4. Left menu → **Google Auth Platform** (or *APIs & Services → OAuth consent screen*) → **Get started**:
   app name `my-studio`, your e-mail as support e-mail, audience **External**, your e-mail as contact →
   **Create**.
5. **Audience** page → click **Publish app** → confirm.
   *Why:* while an app is in "Testing", Google's keys expire after 7 days. Publishing it (without
   verification) keeps the key working. You will see an "unverified app" warning — that is fine,
   it is your own app.
6. **Clients** (or *Credentials*) → **Create client** → type **Web application** → under
   *Authorized redirect URIs* add exactly:
   `https://developers.google.com/oauthplayground` → **Create**.
   Copy the **Client ID** and **Client secret**.

## B. Get your permanent "refresh token"
1. Open **developers.google.com/oauthplayground**.
2. Click the ⚙️ gear (top right) → tick **Use your own OAuth credentials** → paste Client ID and secret → Close.
3. In the left box "Input your own scopes" paste:
   `https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.force-ssl`
   → **Authorize APIs**.
4. Choose the Google account (and the channel, if you have several) → on the warning click
   **Advanced → Go to my-studio (unsafe)** → **Continue / Allow**.
5. Back in the playground: **Exchange authorization code for tokens** → copy the **Refresh token**.

## C. Give them to GitHub
Repository → **Settings → Secrets and variables → Actions → New repository secret**:

| Name | Value |
|---|---|
| `YT_CLIENT_ID` | Client ID |
| `YT_CLIENT_SECRET` | Client secret |
| `YT_REFRESH_TOKEN` | Refresh token |

Now choose **Upload as Private / Unlisted / Public** in the "Make a video" form.

## Good to know
* **New Google apps can only upload Private videos** until Google approves them (a free "API audit"
  form). Until then, open YouTube Studio and switch the video to Public with one click. Everything else
  (title, description, tags, thumbnail, subtitles) is already filled in.
* **Custom thumbnails** need a verified channel: **youtube.com/verify** (free, phone number).
* The video is marked as **altered or synthetic content** (YouTube's AI disclosure) and
  **not made for kids**. Change this in `studio_config.json` if needed.
* The free daily API allowance is enough for several uploads per day.
