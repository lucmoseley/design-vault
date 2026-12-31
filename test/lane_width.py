# measured: 1052 MiB peak at 2 lanes to 1925 at 8, all under this line, #770
BASE_MB, LANE_MB = 800, 145
MOST = 8  # measured: 126-142 s at 8 lanes, the widest timed, #770
MARGIN_PCT = 15  # guess, #770


def width(environ, free_mb):
    charged_mb = environ.get("VAULT_SUITE_MB")
    uncharged_mb = free_mb * 100 // (100 + MARGIN_PCT)
    room = min(free_mb, int(charged_mb)) if charged_mb else uncharged_mb
    return max(1, min(MOST, (room - BASE_MB) // LANE_MB))
