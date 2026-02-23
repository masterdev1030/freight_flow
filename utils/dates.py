from datetime import date, timedelta


def add_business_days(start_date, num_days):
    current = start_date
    added = 0
    while added < num_days:
        current += timedelta(days=1)
        if current.weekday() < 5:
            added += 1
    return current


def business_days_between(start_date, end_date):
    if end_date < start_date:
        return 0
    count = 0
    current = start_date
    while current < end_date:
        current += timedelta(days=1)
        if current.weekday() < 5:
            count += 1
    return count


def estimate_arrival_date(departure, transit_days):
    # transit_days includes weekends (ships don't stop for weekends)
    return departure + timedelta(days=int(transit_days))


def format_date(d):
    if d is None:
        return "N/A"
    return d.strftime("%d %b %Y")


def days_until(target_date, from_date=None):
    if from_date is None:
        from_date = date.today()
    delta = target_date - from_date
    return delta.days
