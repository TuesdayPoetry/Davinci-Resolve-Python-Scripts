import csv
import os
import datetime
# import DaVinciResolveScript as dvr_script

# --- SWITCHES ---
IGNORE_AUDIO_TRACKS = True
IGNORE_NON_VIDEO_FILES = True

# --- VIDEO FILE EXTENSIONS TO INCLUDE ---
VIDEO_EXTENSIONS = {'.mov', '.mp4', '.mxf', '.avi', '.mpg', '.mpeg', '.r3d', '.mkv', '.webm', '.jpg', '.jpeg', '.png', '.exr'}

try:
    scriptName = os.path.basename(__file__)
except NameError:
    scriptName = "Create ShotGrid Playlist from Timeline.py"
scriptVersion = f"{scriptName} v1.0"


def getUniqueCsvPath(basePath):
    if not os.path.exists(basePath):
        return basePath

    base, ext = os.path.splitext(basePath)
    i = 2
    while True:
        newPath = f"{base} ({i}){ext}"
        if not os.path.exists(newPath):
            return newPath
        i += 1

def getTrackName(timeline, trackType, index):
    if trackType == "video":
        return f"V{index}"
    elif trackType == "audio":
        return f"A{index}"
    else:
        return f"{trackType.upper()}{index}"

def getTimelineClipsByTrack(timeline):
    clipsByTrack = {}

    trackTypes = ["video"]
    if not IGNORE_AUDIO_TRACKS:
        trackTypes.append("audio")

    for trackType in trackTypes:
        trackCount = timeline.GetTrackCount(trackType)
        for i in range(1, trackCount + 1):
            clips = timeline.GetItemListInTrack(trackType, i)
            if clips:
                clipNames = set()
                for c in clips:
                    item = c.GetMediaPoolItem()
                    if not item:
                        continue
                    path = item.GetClipProperty("File Path")
                    if not path:
                        continue
                    ext = os.path.splitext(path)[1].lower()
                    if IGNORE_NON_VIDEO_FILES and ext not in VIDEO_EXTENSIONS:
                        continue
                    clipNames.add(os.path.basename(path))
                if clipNames:
                    trackKey = getTrackName(timeline, trackType, i)
                    clipsByTrack[trackKey] = sorted(clipNames)
    return clipsByTrack

def main():
    print(f"\n{scriptVersion} script started")
    print("\nThis will export a CSV playlist to the desktop for all clips in the current timeline")
    
    # resolve = dvr_script.scriptapp("Resolve")
    projectManager = resolve.GetProjectManager()
    project = projectManager.GetCurrentProject()
    projectName = project.GetName()
    dateCode = datetime.datetime.now().strftime("%y%m%d")
    timeline = project.GetCurrentTimeline()

    if not timeline:
        print("\n❌ No active timeline.")
        print("\nScript End\n------------")
        return

    timelineName = timeline.GetName()
    clipsByTrack = getTimelineClipsByTrack(timeline)

    if not clipsByTrack:
        print("\n❌ No valid clips found in timeline.")
        print("\nScript End\n------------")
        return

    allClips = set()
    for names in clipsByTrack.values():
        allClips.update(names)

    rows = []
    # Combined all-track row
    playlistName = f"{dateCode}_{timelineName}_timeline_ALL"
    versions = ", ".join(sorted(allClips))
    description = f"Auto-generated playlist for Resolve timeline '{timelineName}' (all tracks) from project '{projectName}'"
    rows.append([playlistName, versions, description])

    # Per-track rows
    for trackTitle, clipNames in clipsByTrack.items():
        playlistName = f"{dateCode}_{timelineName}_timeline_{trackTitle}"
        versions = ", ".join(clipNames)
        description = f"Auto-generated playlist for Resolve timeline '{timelineName}' track '{trackTitle}' from project '{projectName}'"
        rows.append([playlistName, versions, description])

    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    baseFilename = f"{dateCode}_{timelineName}_playlist.csv"
    outputCsv = getUniqueCsvPath(os.path.join(desktop, baseFilename))

    with open(outputCsv, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Playlist Name", "Versions", "Description"])
        writer.writerows(rows)

    print(f"\n✅ CSV exported succesfully: {outputCsv}")
    print("\nScript End\n------------")

if __name__ == "__main__":
    main()
