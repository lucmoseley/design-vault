# measured: the suite's peak PSS at 2, 4, 6 and 8 lanes stayed under this line, #770
BASE_MB, LANE_MB = 800, 145
MOST = 8  # measured: the widest width timed, #770


def width(free_mb, granted_mb, cores):
    room = free_mb if granted_mb is None else min(free_mb, granted_mb)
    return max(1, min(MOST, cores, int((room - BASE_MB) // LANE_MB)))
