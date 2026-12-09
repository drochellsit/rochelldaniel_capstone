MIN_GAMES = 30
WEEKEND_DAYS = ["Fri", "Sat", "Sun"]


def estimate(past_games, park, month, weekday, day_night, temp_band):
    at_park = past_games[(past_games["park_name"] == park) & (past_games["month"] == month)]

    same_day = at_park["day_of_week"] == weekday
    same_group = at_park["day_of_week"].isin(WEEKEND_DAYS) == (weekday in WEEKEND_DAYS)
    same_time = at_park["day_night"] == day_night
    same_temp = at_park["temp_band"] == temp_band

    ladder = [
        ("park, month, exact weekday, day/night and temperature", same_day & same_time & same_temp),
        ("park, month, exact weekday and day/night", same_day & same_time),
        ("park, month and exact weekday", same_day),
        ("park, month, Fri-Sun or Mon-Thu, and day/night", same_group & same_time),
        ("park, month, and Fri-Sun or Mon-Thu", same_group),
    ]

    for step, (label, match) in enumerate(ladder, start=1):
        matched = at_park[match]
        if len(matched) >= MIN_GAMES:
            return {"index": matched["att_index"].mean(), "n": len(matched),
                    "step": step, "label": label, "enough": True, "games": matched}

    n = len(at_park)
    return {"index": at_park["att_index"].mean() if n > 0 else None, "n": n,
            "step": 6, "label": "park and month only", "enough": n >= MIN_GAMES, "games": at_park}