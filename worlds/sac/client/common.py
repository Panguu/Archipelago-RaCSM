try:
    from worlds.tracker.TrackerClient import UT_VERSION
    from worlds.tracker.TrackerClient import TrackerCommandProcessor as ClientCommandProcessor
    from worlds.tracker.TrackerClient import TrackerGameContext as CommonContext
    tracker_loaded = True
except ImportError:
    from CommonClient import ClientCommandProcessor, CommonContext
    UT_VERSION = None
    tracker_loaded = False

__all__ = ["UT_VERSION", "ClientCommandProcessor", "CommonContext", "tracker_loaded"]
