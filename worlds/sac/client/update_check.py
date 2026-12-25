import json
import re
from asyncio import to_thread
from urllib.request import Request, urlopen

from CommonClient import get_ssl_context, logger
from Utils import Version, tuplize_version
from worlds.sac.world import SecretAgentClankWorld

from .constants import GAME_NAME, RELEASE_TAG_PREFIX, RELEASES_API_URL, RELEASES_PAGE_URL

RELEASES_PER_PAGE = 100
MAX_PAGES = 5
_RELEASE_TAG = re.compile(re.escape(RELEASE_TAG_PREFIX) + r"((?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2})")


def newest_release(releases: list) -> Version | None:
    """The highest stable Secret Agent Clank version among GitHub releases; other worlds' tags are ignored."""
    versions = [
        tuplize_version(match[1])
        for release in releases
        if isinstance(release, dict) and not release.get("draft") and not release.get("prerelease")
        and isinstance(release.get("tag_name"), str) and (match := _RELEASE_TAG.fullmatch(release["tag_name"]))
    ]
    return max(versions, default=None)


def _fetch_newest_release() -> Version | None:
    """Page through releases, newest first, until one is a Secret Agent Clank release."""
    for page in range(1, MAX_PAGES + 1):
        request = Request(
            f"{RELEASES_API_URL}?per_page={RELEASES_PER_PAGE}&page={page}",
            headers={"Accept": "application/vnd.github+json", "User-Agent": "Archipelago-SAC-Client"},
        )
        with urlopen(request, timeout=10, context=get_ssl_context()) as response:
            releases = json.load(response)
        if not isinstance(releases, list):
            raise ValueError("GitHub releases response is not a list")
        newest = newest_release(releases)
        if newest is not None or len(releases) < RELEASES_PER_PAGE:
            return newest
    return None


async def check_for_updates() -> None:
    """Say when a newer release exists. Skipped when running from source, as there is no release to compare."""
    installed = SecretAgentClankWorld.world_version
    if SecretAgentClankWorld.zip_path is None or installed == Version(0, 0, 0):
        return
    try:
        newest = await to_thread(_fetch_newest_release)
    except (OSError, ValueError) as error:
        logger.warning(f"[SAC] Could not check for updates: {error}")
        return
    if newest is not None and newest > installed:
        logger.info(f"\nA new update is available for the {GAME_NAME} Archipelago Randomizer: "
                    f"v{newest.as_simple_string()} (you have v{installed.as_simple_string()})!\n"
                    "Don't update mid-seed! Versions between the client and the seed must match!\n"
                    f"Download it from {RELEASES_PAGE_URL}\n")
