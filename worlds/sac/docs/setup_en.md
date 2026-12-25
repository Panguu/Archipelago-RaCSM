# Secret Agent Clank Archipelago Setup Guide

## What you need

- The latest [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases)
- The latest Secret Agent Clank apworld
- [PCSX2](https://pcsx2.net/downloads/), version 2.0 or newer
- Your own copy of **Secret Agent Clank**, USA version (`SCUS-97623`), as an ISO

---

## Turning on PINE in PCSX2

PINE is how the client talks to PCSX2. You only have to switch it on once.

1. Open PCSX2.
2. Go to **Settings → Advanced** (on older versions it's under **Tools → Settings**).
3. Find **PINE** and tick it. Leave the slot number as it is.
4. Restart PCSX2 if it asks you to.

## Your options file (YAML)

Your YAML file tells the generator how you want your game set up: your goal, which operatives you play as,
what counts as a check, and so on. Everyone in a multiworld brings their own YAML, so you can set your game up
however you like.

To make one, open the Archipelago Launcher and use **Options Creator**, or use **Generate Template Options**
if you'd rather edit the file by hand.

## Making a multiworld

1. Collect everyone's YAML files and put them in the `Players` folder. In the Launcher, **Browse Files** opens it.
2. Click **Generate** in the Launcher. The finished game is saved as a zip in the `output` folder.
3. To play online, upload that zip to the [Archipelago website](https://archipelago.gg/uploads). To host it
   yourself, click **Host** in the Launcher and pick the zip.

## Starting your game

1. Open your `.apsac` file with the Archipelago Launcher, or drag it onto **Secret Agent Clank Client**. You can
   download it from the room page or find it inside the generated zip.
2. **The first time only**, the patcher asks for your Secret Agent Clank ISO and makes a patched copy next to your
   `.apsac` file. Your original ISO is never changed. The patched copy works for every seed made with the same
   version of the apworld, so later seeds skip this step. When you update the apworld, it makes a fresh copy
   automatically.
3. The client opens and connects to your slot by itself.
4. The client starts the patched ISO in PCSX2 for you. The first time, it asks where PCSX2 (`pcsx2-qt.exe`) is
   installed.
5. Once the client says it's connected, start a **New Game**.

> **Start every new seed with a New Game.** Loading a save from a different seed mixes up your items and checks.
> To carry on with a seed you've already started, reconnect to the same room and load the save you were using
> for it.

## Your host.yaml settings

The client remembers a few things in `host.yaml`, under `secret_agent_clank_options`. You can change them there
whenever you like.

| Setting | What it does |
|---|---|
| `iso_file` | Where your clean Secret Agent Clank ISO is. The patcher fills this in the first time you pick one. |
| `pcsx2_path` | Where PCSX2 is installed. The client fills this in the first time it starts the game. |
| `iso_start` | Whether the client starts the game in PCSX2 for you. Set it to `false` if you'd rather open the patched ISO in PCSX2 yourself. |

## Client commands

Type these into the client window.

| Command | What it does |
|---|---|
| `/deathlink [on/off/status]` | Turn DeathLink on or off for this session. |
| `/ringlink [on/off/status]` | Turn Ring Link on or off for this session. |
| `/ringlink_base_multiplier [100-10000]` | Change how many bolts one ring is worth. |
| `/traplink [on/off/status]` | Turn Trap Link on or off for this session. |
| `/reset_trap` | Clear every trap that's currently active. |
| `/reconnect` | Try connecting to PCSX2 again if the client has given up. |
| `/sac_info` | Show your slot's options and what the client can see in the game. Handy when asking for help. |
| `/debug [on/off]` | Show extra messages for troubleshooting. |

---

## Troubleshooting

**The client says "Wrong game in PCSX2"**
PCSX2 is running something other than the patched ISO for your apworld version. Boot the patched ISO the client
made (it's next to your `.apsac`), and boot it fresh rather than loading a savestate. Savestates made with the
original game or an older patch won't work.

**Loading screens wait for a moment**
That's normal. While the client is connected, each level waits briefly so the client can set up your items and
checks for it. If it stays stuck, the client has probably lost its connection: reconnect it, or close it and the
game will carry on without it.

**I received an item but it's not showing up**
The client reconnects to PCSX2 by itself and gives you everything you've received so far. If you've just
restarted PCSX2, give it up to 30 seconds.

**Vendor purchases aren't counting**
Make sure the client is connected *before* you open the vendor menu.

**Still stuck?** Join the [Archipelago Discord](https://discord.gg/archipelago) and ask in the
`[PS2] Secret Agent Clank` thread in the `future-game-design` forum.
