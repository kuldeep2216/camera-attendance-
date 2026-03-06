from datetime import time

# Office Timing
SHIFT_START = time(9, 0)
SHIFT_END = time(18, 0)
GRACE_PERIOD_MINS = 15

# Lunch Window
LUNCH_START = time(13, 0)
LUNCH_END = time(14, 0)

# Categories
LATE_THRESHOLD = time(9, 15)
EARLY_EXIT_THRESHOLD = time(18, 0)