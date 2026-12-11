from datetime import datetime
from decimal import Decimal


def calculate_attendance(start_date, start_time, stop_date, stop_time, break_time, profile):

   
    start = datetime.combine(start_date, start_time)
    stop = datetime.combine(stop_date, stop_time)

    difference = stop - start

    total_hours = Decimal(str(difference.total_seconds())) / Decimal('3600')

    duration = total_hours - Decimal(str(break_time))
    duration = duration.quantize(Decimal('0.01'))

  
    profile_working_time = profile.working_time

    if duration > profile_working_time:
        working_time = profile_working_time
        over_time = duration - profile_working_time

    else:
        working_time = duration
        over_time = Decimal('0')

  
    normal_hourly_wage = profile.wage / profile.working_time

    normal_amount = working_time * normal_hourly_wage


    overtime_amount = over_time * profile.over_time_wage


    amount = normal_amount + overtime_amount

    amount = amount.quantize(Decimal('0.01'))

    return duration, working_time, over_time, amount