import settings
from worlds.sac.iso_patcher.filenames import EXECUTABLE
from worlds.sac.iso_patcher.iso import ISOImage


class SecretAgentClankSettings(settings.Group):
    class ISOFile(settings.UserFilePath):
        """Clean USA SCUS-97623 ISO. Patching always writes a separate copy."""
        description = "Secret Agent Clank (USA) ISO"

        @classmethod
        def validate(cls, path: str) -> None:
            # A cheap disc check when browsing; patching verifies the full hash.
            with open(path, "rb") as stream:
                if EXECUTABLE not in ISOImage(stream).files:
                    raise ValueError("Not the USA (SCUS-97623) Secret Agent Clank disc")

    class PCSX2Path(settings.UserFilePath):
        """PCSX2 (pcsx2-qt.exe), used to boot the patched ISO. The client asks for it the first time."""
        description = "PCSX2 (pcsx2-qt)"
        is_exe = True

    class ISOStart(settings.Bool):
        """Boot the patched ISO in PCSX2 after opening a .apsac. Set to false to boot it yourself."""

    iso_file: ISOFile = ISOFile("Secret Agent Clank (USA) (En,Fr,De,Es,It).iso")
    pcsx2_path: PCSX2Path = PCSX2Path("pcsx2-qt")
    iso_start: ISOStart | bool = True
