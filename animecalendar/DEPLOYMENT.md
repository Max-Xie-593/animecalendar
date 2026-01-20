# Vercel Deployment Guide

This document outlines the steps and configuration details required to deploy the **AnimeCalendar** application to [Vercel](https://vercel.com).

## Prerequisites
1.  **Vercel Account**: Ensure you have an account at [vercel.com](https://vercel.com/signup).
2.  **Vercel CLI**: Install the Vercel CLI (optional but recommended for local testing and manual deploys).
    ```bash
    npm i -g vercel
    ```

## Project Configuration
The project is already configured for Vercel deployment with the following key files:

-   `vercel.json`: Configures the routing and runtime.
-   `animecalendar/build.sh`: A custom build script that handles dependency installation, SCSS compilation, and static file collection.
-   `requirements.txt`: Lists Python dependencies.
-   `Pipfile` / `Pipfile.lock`: Ensures deterministic dependency resolution.

### Key Deployment Settings
-   **Output Directory**: The build script outputs static assets to `public/static`, which Vercel serves automatically.
-   **WSGI**: The application uses `api/index.py` as the entry point for the serverless function.

## Environment Variables
The following environment variables **must** be configured in your Vercel Project Settings (Settings > Environment Variables).

| Variable Name | Value (Example/Description) | Required? |
| :--- | :--- | :--- |
| `MAL_CLIENT_ID` | Your MyAnimeList API Client ID | **Yes** |
| `MAL_CLIENT_SECRET` | Your MyAnimeList API Client Secret | **Yes** |
| `SECRET_KEY` | A long, random string for Django security | **Yes** |
| `DEBUG` | `False` (for production) | **Yes** |
| `BUILD_MODE` | `True` (During Build Config only - see below) | **No** (Handled by script) |

> **Note**: `BUILD_MODE` is automatically set to `True` inside `build.sh`. You do generally **not** need to set this in the Vercel dashboard unless you have specific build overrides.

## Deployment Steps

### Method 1: Git Integration (Recommended)
1.  Push your code to a Git repository (GitHub, GitLab, Bitbucket).
2.  Import the project in Vercel.
3.  Vercel will detect the configuration.
4.  **Important**: Override the **Build Command** in Vercel Project Settings if it's not detected automatically.
    -   **Build Command**: `bash build.sh` (Ensure your Root Directory is set to `animecalendar` if not automatic)
    -   **Output Directory**: `public` (The script creates this)
    -   **Install Command**: (Leave empty, the build script handles pip install)
5.  Add the Environment Variables listed above.
6.  Deploy!

### Method 2: Vercel CLI
Run the following command from the inner `animecalendar` directory (where `vercel.json` is located):

```bash
vercel --prod
```

If prompted for settings:
-   **Build Command**: `bash build.sh`
-   **Output Directory**: `public`

## Troubleshooting

### Static Files Not Loading
-   Ensure `build.sh` ran successfully. Check the build logs for "Verifying staticfiles content".
-   Verify that `public/static/cal/scss/style.css` exists in the build output.

### 500 Server Error
-   Check Vercel Logic logs (Runtime Logs).
-   Ensure `ALLOWED_HOSTS` in `settings.py` includes `.vercel.app` (This is already configured).
-   Verify `MAL_CLIENT_ID` and `MAL_CLIENT_SECRET` are correct.

### MyAnimeList Login Redirect Loop or Error
-   Ensure your **MyAnimeList API App Settings** have the correct **Callback URL**.
-   It should match your Vercel domain: `https://<your-project-name>.vercel.app/callback`
