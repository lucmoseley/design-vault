import atexit
import contextlib
import os
import traceback


def opener(runner):
    # #752
    stack = contextlib.ExitStack()
    opened = []

    def browser():
        if not opened:
            opened.append(stack.enter_context(runner.chromium()))
        return opened[0]

    @atexit.register
    def close():
        if not opened:
            return
        from playwright.sync_api import Error as PlaywrightError

        try:
            stack.close()
        except (runner.HungCallError, PlaywrightError):
            traceback.print_exc()
            os._exit(1)

    return browser
