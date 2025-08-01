import csv
import os
import datetime
# import DaVinciResolveScript as dvr_script

# --- SWITCHES ---
RECURSE_SUB_BINS = False
IGNORE_NON_VIDEO_FILES = True

# --- VIDEO FILE EXTENSIONS TO INCLUDE ---
VIDEO_EXTENSIONS = {'.mov', '.mp4', '.mxf', '.avi', '.mpg', '.mpeg', '.r3d', '.mkv', '.webm', '.jpg', '.jpeg', '.png', '.exr'}

try:
    scriptName = os.path.basename(__file__)
except NameError:
    scriptName = "Create ShotGrid Playlist from Bin.py"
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

def getBinClipNames(clips):
    clipNames = set()
    for c in clips:
        path = c.GetClipProperty("File Path")
        if not path:
            print(f"⏩ Skipping clip: No file path for {c.GetName()}")
            continue
        ext = os.path.splitext(path)[1].lower()
        if IGNORE_NON_VIDEO_FILES and ext not in VIDEO_EXTENSIONS:
            print(f"⏩ Skipping non-video file {c.GetName()}")
            continue
        clipNames.add(os.path.basename(path))
    return sorted(clipNames)

def getClipsInBin(bin, recurse=False):
    clips = list(bin.GetClips().values())
    if recurse:
        for subBin in bin.GetSubBins():
            clips.extend(getClipsInBin(subBin, recurse=True))
    return clips

def main():
    print(f"\n{scriptVersion} script started")
    print("\nThis will export a CSV playlist to the desktop for all clips in the current bin")

    # resolve = dvr_script.scriptapp("Resolve")
    projectManager = resolve.GetProjectManager()
    project = projectManager.GetCurrentProject()
    mediaPool = project.GetMediaPool()
    currentBin = mediaPool.GetCurrentFolder()
    binClips = getClipsInBin(currentBin, recurse=RECURSE_SUB_BINS)

    if not binClips:
        print("\n❌ No clips found in the current bin.")
        print("\nScript End\n------------")
        return

    binName = currentBin.GetName()
    projectName = project.GetName()
    dateCode = datetime.datetime.now().strftime("%y%m%d")

    clipNames = getBinClipNames(binClips)
    if not clipNames:
        print("\n❌ No valid clips with matching extensions found.")
        print("\nScript End\n------------")
        return

    playlistName = f"{dateCode}_{binName}_bin"
    versions = ", ".join(clipNames)
    description = f"Auto-generated playlist for Resolve bin '{binName}' from project '{projectName}'"
    rows = [[playlistName, versions, description]]

    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    baseFilename = f"{dateCode}_{binName}_playlist.csv"
    outputCsv = getUniqueCsvPath(os.path.join(desktop, baseFilename))

    with open(outputCsv, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Playlist Name", "Versions", "Description"])
        writer.writerows(rows)

    print(f"\n✅ CSV exported successfully: {outputCsv}")
    print("\nScript End\n------------")

if __name__ == "__main__":
    main()
