import os
from datetime import datetime
from collections import Counter
# import DaVinciResolveScript as dvr_script

# --- SWITCHES ---
IGNORE_NON_VIDEO_FILES = True

# --- VIDEO FILE EXTENSIONS TO INCLUDE ---
VIDEO_EXTENSIONS = {'.mov', '.mp4', '.mxf', '.avi', '.mpg', '.mpeg', '.r3d', '.mkv', '.webm', '.jpg', '.jpeg', '.png', '.exr'}

try:
    scriptName = os.path.basename(__file__)
except:
    scriptName = "Remove Duplicates from Bin.py"
scriptVersion = f"{scriptName} v1.1"

def main():
    print(f"\n{scriptVersion} script started")
    print("\nThis will remove all unused duplicate clips in the open bin")

    # resolve = dvr_script.scriptapp("Resolve")
    projectManager = resolve.GetProjectManager()
    project = projectManager.GetCurrentProject()
    mediaPool = project.GetMediaPool()
    currentBin = mediaPool.GetCurrentFolder()
    binClips = currentBin.GetClipList()
    binName = currentBin.GetName()

    if not binClips:
        print("\n❌ No clips found in current bin.")
        print("\nScript End\n------------")
        return

    # Sort clips alphabetically by name
    binClips.sort(key=lambda clip: clip.GetName().lower())

    nameMap = {}

    for clip in binClips:
        filePath = clip.GetClipProperty("File Path")
        name = clip.GetName()
        usage = int(clip.GetClipProperty("Usage") or 0)

        ext = os.path.splitext(filePath)[1].lower()
        if IGNORE_NON_VIDEO_FILES and ext not in VIDEO_EXTENSIONS:
            print(f"⏩ Skipping non-video file: {clip.GetName()}")
            continue

        if name not in nameMap:
            nameMap[name] = []

        nameMap[name].append((clip, usage))

    # Print clip status
    print("\nClips in bin summary:")
    for name, clipList in sorted(nameMap.items()):
        if len(clipList) == 1:
            print(f"Unique: {name}")
        else:
            print(f"Duplicate: {name} 👥 {name}")

    # Process duplicates
    usedDuplicates = []
    clipsToDelete = []

    for name, clipList in nameMap.items():
        if len(clipList) < 2:
            continue

        usedClips = [clip for clip, usage in clipList if usage > 0]
        unusedClips = [clip for clip, usage in clipList if usage == 0]

        if usedClips:
            usedDuplicates.extend(usedClips)
            clipsToDelete.extend(unusedClips)
        else:
            clipsToDelete.extend(unusedClips[1:])  # keep one unused clip

    if usedDuplicates:
        print("\nThese duplicates are used in timelines and won't be removed:")
        for clip in usedDuplicates:
            print(f"⏩ Skipping duplicate {clip.GetName()}")

    if not clipsToDelete:
        print(f"\n🚫 No unused duplicate clips to remove in bin '{binName}'.")
        print("\nScript End\n------------")
        return

    print(f"\nRemoving unused duplicates from this bin '{binName}'...")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    deletedNames = [clip.GetName() for clip in clipsToDelete]
    nameCounts = Counter(deletedNames)
    mediaPool.DeleteClips(clipsToDelete)

    if nameCounts:
        print(f"\n{timestamp}\n✅ These unused duplicate clips were successfully removed from Resolve project '{project.GetName()}':\n")
        for name, count in sorted(nameCounts.items()):
            print(f"👥 {name} x{count}")
    else:
        print("\n✅ No unused duplicate clips were removed.")
    print("\nScript End\n------------")

if __name__ == "__main__":
    main()
