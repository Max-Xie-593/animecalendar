import pytest
from backend.services.layout_service import layout_schedule
from backend.services.mal_service import MalService


def test_layout_schedule_simple():
    shows = [
        {"title": "Show A", "day": "Monday", "time": "20:00", "duration": 30},
        {"title": "Show B", "day": "Monday", "time": "21:00", "duration": 30},
    ]
    schedule, daily_max_cols = layout_schedule(shows)

    assert len(schedule["Monday"]) == 2
    assert daily_max_cols["Monday"] == 1
    assert schedule["Monday"][0].top == 20 * 60
    assert schedule["Monday"][0].width_pct == 100.0


def test_layout_schedule_overlap_clustering():
    shows = [
        {"title": "Show Overlap 1", "day": "Tuesday", "time": "20:00", "duration": 60},
        {"title": "Show Overlap 2", "day": "Tuesday", "time": "20:30", "duration": 60},
    ]
    schedule, daily_max_cols = layout_schedule(shows)

    assert len(schedule["Tuesday"]) == 2
    assert daily_max_cols["Tuesday"] == 2
    s1 = schedule["Tuesday"][0]
    s2 = schedule["Tuesday"][1]
    assert s1.max_cols == 2
    assert s2.max_cols == 2
    assert s1.width_pct == 50.0
    assert s2.width_pct == 50.0
    assert s1.col_idx != s2.col_idx


def test_layout_schedule_midnight_crossover():
    shows = [
        {"title": "Late Show", "day": "Monday", "time": "23:30", "duration": 60},
    ]
    schedule, _ = layout_schedule(shows)

    # Should be split into Monday (part 1) and Tuesday (part 2)
    assert len(schedule["Monday"]) == 1
    assert len(schedule["Tuesday"]) == 1

    part1 = schedule["Monday"][0]
    assert part1.time == "23:30"
    assert part1.duration == 30
    assert part1.end_time == "24:00"

    part2 = schedule["Tuesday"][0]
    assert part2.time == "00:00"
    assert part2.duration == 30


def test_convert_jst_to_timezone():
    # Monday 20:00 JST (UTC+9) -> UTC is Monday 11:00
    day, time = MalService.convert_jst_to_local("Monday", "20:00", "UTC")
    assert day == "Monday"
    assert time == "11:00"

    # Monday 04:00 JST (UTC+9) -> UTC is Sunday 19:00 (crosses day boundary backwards)
    day, time = MalService.convert_jst_to_local("Monday", "04:00", "UTC")
    assert day == "Sunday"
    assert time == "19:00"


def test_season_detection():
    year, season = MalService.get_current_season()
    assert isinstance(year, int)
    assert season in ["winter", "spring", "summer", "fall"]


def test_process_nodes_rating_classes():
    mock_nodes = [
        {
            "node": {
                "id": 101,
                "title": "Top Tier Anime",
                "mean": 8.5,
                "status": "currently_airing",
                "broadcast": {"day_of_the_week": "monday", "start_time": "20:00"},
            }
        },
        {
            "node": {
                "id": 102,
                "title": "Decent Anime",
                "mean": 6.8,
                "status": "currently_airing",
                "broadcast": {"day_of_the_week": "monday", "start_time": "21:00"},
            }
        },
        {
            "node": {
                "id": 103,
                "title": "Low Score Anime",
                "mean": 5.2,
                "status": "currently_airing",
                "broadcast": {"day_of_the_week": "monday", "start_time": "22:00"},
            }
        },
        {
            "node": {
                "id": 104,
                "title": "Upcoming Anime",
                "mean": None,
                "status": "not_yet_aired",
                "broadcast": {"day_of_the_week": "monday", "start_time": "23:00"},
            }
        },
    ]

    processed = MalService.process_nodes(mock_nodes, "UTC")
    assert len(processed) == 4
    assert processed[0]["color_class"] == "rating-green"
    assert processed[1]["color_class"] == "rating-yellow"
    assert processed[2]["color_class"] == "rating-red"
    assert processed[3]["color_class"] == "rating-blue"
