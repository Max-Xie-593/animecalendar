import os
import sys
from typing import List, Dict, Tuple, Any

backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

try:
    from models.schemas import AnimeShow
except ImportError:
    from backend.models.schemas import AnimeShow


DAYS_OF_WEEK = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']


def layout_schedule(shows_data: List[Dict[str, Any]]) -> Tuple[Dict[str, List[AnimeShow]], Dict[str, int]]:
    """
    Processes raw show dictionaries and organizes them into a weekly schedule
    with layout coordinates (top, left_pct, width_pct, col_idx, max_cols)
    optimized for responsive calendar grid and timeline rendering.
    """
    schedule: Dict[str, List[Dict[str, Any]]] = {day: [] for day in DAYS_OF_WEEK}
    daily_max_cols: Dict[str, int] = {day: 1 for day in DAYS_OF_WEEK}

    processed_shows: List[Dict[str, Any]] = []

    # First pass: Parse times and handle midnight crossovers
    for show in shows_data:
        day = show.get('day')
        if day not in DAYS_OF_WEEK:
            continue

        time_str = show.get('time', '')
        try:
            start_hour, start_minute = map(int, time_str.split(':'))
        except (ValueError, AttributeError):
            continue

        start_total = start_hour * 60 + start_minute
        duration = show.get('duration', 30)

        # Filter out 0-duration shows
        if duration <= 0:
            continue

        # Check for midnight crossover (e.g. airs at 23:30 for 60 mins)
        if start_total + duration > 1440:
            # Part 1 stays on current day until midnight (minute 1440)
            part1_duration = 1440 - start_total
            show_part1 = show.copy()
            show_part1['duration'] = part1_duration
            show_part1['end_time'] = "24:00"
            show_part1['top'] = start_total
            processed_shows.append(show_part1)

            # Part 2 moves to next day at 00:00
            part2_duration = duration - part1_duration
            current_day_idx = DAYS_OF_WEEK.index(day)
            next_day = DAYS_OF_WEEK[(current_day_idx + 1) % 7]

            part2 = show.copy()
            part2['day'] = next_day
            part2['time'] = "00:00"
            part2['duration'] = part2_duration
            p2_end_h = (part2_duration // 60) % 24
            p2_end_m = part2_duration % 60
            part2['end_time'] = f"{p2_end_h:02d}:{p2_end_m:02d}"
            part2['top'] = 0
            processed_shows.append(part2)
        else:
            show_item = show.copy()
            total_minutes = start_total + duration
            end_h = (total_minutes // 60) % 24
            end_m = total_minutes % 60
            show_item['end_time'] = f"{end_h:02d}:{end_m:02d}"
            show_item['top'] = start_total
            processed_shows.append(show_item)

    # Group into days
    for show in processed_shows:
        d = show.get('day')
        if d in schedule:
            schedule[d].append(show)

    # Second pass: Clustering & column allocation per day
    final_schedule: Dict[str, List[AnimeShow]] = {day: [] for day in DAYS_OF_WEEK}

    for day in DAYS_OF_WEEK:
        day_shows = schedule[day]
        if not day_shows:
            continue

        # Sort chronologically by start time, then duration
        day_shows.sort(key=lambda x: (x.get('top', 0), -x.get('duration', 0)))

        clusters: List[List[Dict[str, Any]]] = []
        current_cluster: List[Dict[str, Any]] = []
        cluster_end = -1

        for show in day_shows:
            start = show['top']
            end = start + show['duration']

            if current_cluster and start >= cluster_end:
                clusters.append(current_cluster)
                current_cluster = []
                cluster_end = -1

            current_cluster.append(show)
            cluster_end = max(cluster_end, end)

        if current_cluster:
            clusters.append(current_cluster)

        # Lay out each cluster into columns
        for cluster in clusters:
            columns: List[int] = []  # tracks end time of each column

            for show in cluster:
                show_start = show['top']
                show_end = show['top'] + show['duration']
                placed = False

                for col_idx, col_end_time in enumerate(columns):
                    if col_end_time <= show_start:
                        columns[col_idx] = show_end
                        show['col_idx'] = col_idx
                        placed = True
                        break

                if not placed:
                    show['col_idx'] = len(columns)
                    columns.append(show_end)

            max_cols = max(1, len(columns))
            if max_cols > daily_max_cols[day]:
                daily_max_cols[day] = max_cols

            width_pct = round(100.0 / max_cols, 2)
            for show in cluster:
                show['max_cols'] = max_cols
                show['width_pct'] = width_pct
                show['left_pct'] = round(show['col_idx'] * width_pct, 2)
                final_schedule[day].append(AnimeShow(**show))

    return final_schedule, daily_max_cols
