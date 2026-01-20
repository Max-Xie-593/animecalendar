# AnimeCalendar

**AnimeCalendar** is a modern, responsive web application that reimagines how you interact with anime schedules. By integrating with the MyAnimeList API, it transforms standard seasonal charts and your personal watch lists into beautiful, easy-to-read weekly schedules and calendars.

## Features

-   **Seasonal Browser**: Instantly view the airing schedule for any season (Winter, Spring, Summer, Fall) and year.
-   **Personalized Schedules**: Log in with your MyAnimeList account to generate a schedule tailored specifically to your "Watching" and "Plan to Watch" lists.
-   **Multiple Views**:
    -   **Weekly Schedule**: A vertical, time-ordered list of your shows.
    -   **Weekly Calendar**: A classic grid-based calendar view.
    -   **Horizontal Timeline**: A scenic, side-scrolling timeline of the week.
-   **Automatic Timezone Conversion**: Air times are automatically converted from JST (Japan Standard Time) to your local timezone.
-   **Export to Image**: Download your customized schedule as a high-quality PNG image to share or keep as a desktop wallpaper.
-   **Modern Design**: Features a sleek UI with glassmorphism effects, dynamic seasonal backgrounds, and responsive layouts.

## Tech Stack

-   **Backend**: Django 5 (Python)
-   **Frontend**: HTML5, SCSS (Sass), Vanilla JavaScript
-   **API**: MyAnimeList API v2
-   **Deployment**: Vercel (Serverless)
-   **CSS Processing**: django-sass-processor (LibSass)
-   **Components**: django-components

## Prerequisites

Before generating the documentation or running the project, ensure you have the following:

-   **Python 3.10** or higher.
-   **MyAnimeList API Credentials**: You need a Client ID and Client Secret from MyAnimeList. API configuration can be tricky; please refer to this helpful guide: [Getting Started with the MAL API](https://myanimelist.net/forum/?topicid=1973141).

## Installation

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/yourusername/animecalendar.git
    cd animecalendar
    ```

2.  **Install Dependencies**
    This project uses `Pipenv` for dependency management, but a `requirements.txt` is also provided.

    *Using Pipenv:*
    ```bash
    pipenv install
    pipenv shell
    ```

    *Using pip:*
    ```bash
    pip install -r animecalendar/requirements.txt
    ```

3.  **Environment Configuration**
    Create a `.env` file in the `animecalendar` directory (same level as `manage.py`) or set environment variables in your terminal/IDE.
    ```env
    DEBUG=True
    SECRET_KEY=your_random_secret_string
    MAL_CLIENT_ID=your_mal_client_id
    MAL_CLIENT_SECRET=your_mal_client_secret
    ```

## Running Locally

1.  **Navigate to the project root**:
    ```bash
    cd animecalendar
    ```

2.  **Run the development server**:
    ```bash
    python manage.py runserver
    ```

3.  **Access the application**:
    Open your browser and navigate to `http://127.0.0.1:8000/`.

4.  **Notes on SCSS**:
    The project uses `django-sass-processor`. In development (DEBUG=True), SCSS files are compiled on the fly.

## Deployment

This project is optimized for serverless deployment on **Vercel**.
For detailed deployment instructions, please refer to [DEPLOYMENT.md](animecalendar/DEPLOYMENT.md).

## Project Structure

```text
AnimeCalendar/
├── animecalendar/          # Main project directory
│   ├── api/                # Vercel serverless entry point
│   ├── cal/                # Main application (Views, Services, Templates)
│   ├── mysite/             # Django project settings
│   ├── static/             # Static assets (SCSS, JS, Images)
│   ├── build.sh            # Vercel build script
│   └── manage.py           # Django management script
├── README.md               # Project documentation
└── .gitignore
```
