from worlds.LauncherComponents import (
    Component,
    SuffixIdentifier,
    Type,
    components,
    icon_paths,
    launch_subprocess,
)
from worlds.sac.iso_patcher import SACPatch

from .world import SecretAgentClankWorld

__all__ = ["SecretAgentClankWorld"]


def run_client(*args: str):
    # Imported when launched, so generating seeds doesn't load the client and Kivy.
    from worlds.sac.client import run_client as client_main
    launch_subprocess(client_main, name="SACClient", args=args)


components.append(Component(
    "Secret Agent Clank Client",
    func=run_client,
    component_type=Type.CLIENT,
    file_identifier=SuffixIdentifier(SACPatch.patch_file_ending),
    description="Launch the Client for connecting to Secret Agent Clank.",
    icon="sac_icon",
))

icon_paths["sac_icon"] = f"ap:{__name__}/icon/AP_Icon.png"
