import os
import subprocess
# import DaVinciResolveScript as dvr_script

# --- SETTINGS ---
IGNORE_AUDIO_TRACKS = True
IGNORE_NON_VIDEO_FILES = True

# --- VIDEO FILE EXTENSIONS TO INCLUDE ---
VIDEO_EXTENSIONS = {'.mov', '.mp4', '.mxf', '.avi', '.mpg', '.mpeg', '.r3d', '.mkv', '.webm', '.jpg', '.jpeg', '.png', '.exr'}

try:
    scriptName = os.path.basename(__file__)
except NameError:
    scriptName = "Play Timeline Clips in RV.py"
scriptVersion = f"{scriptName} v1.0"

try:
    scriptName = os.path.basename(__file__)
except NameError:
    scriptName = "Play Timeline in RV.py"
scriptVersion = f"{scriptName} v1.0"

# --- RV EXECUTABLE PATH (edit if needed) ---
RV_PATH = "C:\\Program Files\\ShotGrid\\RV-2022.3.1\\bin\\rv.exe"


def getTimelineClipPaths(timeline):
    items = []
    trackTypes = ["video"]
    if not IGNORE_AUDIO_TRACKS:
        trackTypes.append("audio")

    for trackType in trackTypes:
        for i in range(1, timeline.GetTrackCount(trackType) + 1):
            for c in timeline.GetItemListInTrack(trackType, i):
                item = c.GetMediaPoolItem()
                if not item:
                    continue
                path = item.GetClipProperty("File Path")
                if not path:
                    print(f"⏩ Skipping clip: No file path for {c.GetName()}")
                    continue
                ext = os.path.splitext(path)[1].lower()
                if IGNORE_NON_VIDEO_FILES and ext not in VIDEO_EXTENSIONS:
                    print(f"⏩ Skipping non-video file: {c.GetName()}")
                    continue
                items.append((c.GetStart(), path))

    sortedPaths = [p for _, p in sorted(items)]
    return sortedPaths


def main():
    print(f"\n{scriptVersion} script started")
    print("\nThis will open all valid clips in the current timeline in RV")

    if not os.path.exists(RV_PATH):
        print(f"\n❌ RV not found at path: {RV_PATH}")
        print("Please check the RV_PATH in the script and update it to the correct location.")
        print("\nScript End\n------------")
        return

    # resolve = dvr_script.scriptapp("Resolve")
    projectManager = resolve.GetProjectManager()
    project = projectManager.GetCurrentProject()
    timeline = project.GetCurrentTimeline()

    if not timeline:
        print("⚠️ No active timeline.")
        print("\nScript End\n------------")
        return

    clipPaths = getTimelineClipPaths(timeline)
    if not clipPaths:
        print("⚠️ No valid clips found.")
        print("\nScript End\n------------")
        return

    try:
        subprocess.Popen([RV_PATH] + clipPaths)
        print(f"\n✅ Launching RV with {len(clipPaths)} clips...\n")
    except Exception as e:
        print(f"❌ Failed to launch RV: {e}")
    print("\nScript End\n------------")

if __name__ == "__main__":
    main()
