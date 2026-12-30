# Sampled peak PSS of check-access.test.py at 2, 4, 6 and 8 lanes: 1052, 1339, 1554, 1925 MiB at most, under this line, #770
BASE_MB, LANE_MB = 800, 145
MOST = 8  # the widest measured, #770


def width(free_mb, granted_mb, cores):
    room = free_mb if granted_mb is None else min(free_mb, granted_mb)
    return max(1, min(MOST, cores, int((room - BASE_MB) // LANE_MB)))
