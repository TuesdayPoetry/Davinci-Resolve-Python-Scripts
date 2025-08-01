import os
import re
# import DaVinciResolveScript as dvr_script

IGNORE_NON_VIDEO_FILES = True
VIDEO_EXTENSIONS = {'.mov', '.mp4', '.mxf', '.avi', '.mpg', '.mpeg', '.r3d', '.mkv', '.webm', '.jpg', '.jpeg', '.png', '.exr'}

try:
    scriptName = os.path.basename(__file__)
except NameError:
    scriptName = "Create Latest Version Timeline Track.py"
scriptVersion = f"{scriptName} v1.0"

def findLatestVersionFile(directory, baseName, ext):
    pattern = re.compile(rf'^{re.escape(baseName)}_v(\d{{1,4}})\.{re.escape(ext)}$', re.IGNORECASE)
    latestFile = None
    maxVersion = -1
    for file in os.listdir(directory):
        match = pattern.match(file)
        if match:
            version = int(match.group(1))
            if version > maxVersion:
                maxVersion = version
                latestFile = os.path.join(directory, file)
    return latestFile

def main():
    print(f"\n{scriptVersion} script started")
    print("\nThis will duplicate all tracks in the current timeline and update the duplicate tracks with the latest clip versions")

    # resolve = dvr_script.scriptapp("Resolve")
    projectManager = resolve.GetProjectManager()
    project = projectManager.GetCurrentProject()
    mediaPool = project.GetMediaPool()
    timeline = project.GetCurrentTimeline()
    masterBin = mediaPool.GetRootFolder()

    if not timeline:
        print("❌ No active timeline.")
        return

    timelineName = timeline.GetName()
    print(f"📋 Working in timeline: {timelineName}")

    timelineItems = timeline.GetItemListInTrack("video", 1)
    if not timelineItems:
        print("❌ No clips found on video track 1.")
        return

    newBin = mediaPool.AddSubFolder(masterBin, timestamp)
    if not newBin:
        print("❌ Failed to create bin.")
        return

    updatedClips = []
    newTrackIndex = timeline.GetTrackCount("video") + 1

    for item in timelineItems:
        mediaPoolItem = item.GetMediaPoolItem()
        if not mediaPoolItem:
            continue

        filePath = mediaPoolItem.GetClipProperty("File Path")
        if not filePath:
            continue

        ext = os.path.splitext(filePath)[1].lower()
        if IGNORE_NON_VIDEO_FILES and ext not in VIDEO_EXTENSIONS:
            continue

        directory = os.path.dirname(filePath)
        filename = os.path.basename(filePath)
        name, _ = os.path.splitext(filename)
        versionMatch = re.match(r'(.*)_v\d{1,4}', name)
        if not versionMatch:
            continue

        baseName = versionMatch.group(1)
        latestFile = findLatestVersionFile(directory, baseName, ext[1:])
        if not latestFile or os.path.abspath(latestFile) == os.path.abspath(filePath):
            continue

        imported = mediaPool.ImportMedia([latestFile])
        if not imported:
            print(f"⚠️ Failed to import {latestFile}")
            continue

        importedItem = None
        for clip in newBin.GetClipList():
            if latestFile in clip.GetClipProperty("File Path"):
                importedItem = clip
                break

        if not importedItem:
            print(f"⚠️ Could not find imported clip in bin for {latestFile}")
            continue

        startTimecode = item.GetProperty("Start")
        if not startTimecode:
            print(f"⚠️ Could not get start time for clip {mediaPoolItem.GetName()}")
            continue

        success = timeline.InsertClip(importedItem, startTimecode, newTrackIndex)
        if success:
            updatedClips.append(importedItem.GetName())
        else:
            print(f"❌ Failed to insert {importedItem.GetName()} at {startTimecode}")

    if updatedClips:
        timeline.SetTrackName("video", newTrackIndex, timestamp)
        print(f"\n✅ Updated and added {len(updatedClips)} clips to track '{timestamp}'")
    else:
        print("\n🚫 No clips updated")

    print("Script complete.\n")

if __name__ == "__main__":
    main()
