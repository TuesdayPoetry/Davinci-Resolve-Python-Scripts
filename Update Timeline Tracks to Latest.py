import os, re
from datetime import datetime
# import DaVinciResolveScript as dvr_script

VIDEO_EXTENSIONS = {'.mov', '.mp4', '.mxf', '.avi', '.mpg', '.mpeg', '.r3d', '.mkv', '.webm'}

try:
    scriptName = os.path.basename(__file__)
except NameError:
    scriptName = "Update Timeline Tracks to Latest.py"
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

def updateImportedClips():
    mp = resolve.GetProjectManager().GetCurrentProject().GetMediaPool()
    currentBin = mp.GetCurrentFolder()
    binClips = currentBin.GetClipList()
    updatedVersions = []

    for clip in binClips:
        filePath = clip.GetClipProperty("File Path")
        if not filePath:
            print(f"⏩ Skipping clip: No file path for {clip.GetName()}")
            continue

        ext = os.path.splitext(filePath)[1].lower()
        if ext not in VIDEO_EXTENSIONS:
            print(f"⏩ Skipping non-video file: {os.path.basename(filePath)}")
            continue

        directory = os.path.dirname(filePath)
        filename = os.path.basename(filePath)
        name, _ = os.path.splitext(filename)

        versionMatch = re.match(r'(.*)_v\d{1,4}', name)
        if not versionMatch:
            continue

        baseName = versionMatch.group(1)
        latestFile = findLatestVersionFile(directory, baseName, ext[1:])  # ext without dot

        if latestFile and os.path.abspath(latestFile) != os.path.abspath(filePath):
            print(f"Updating: {filename}  ➤  {os.path.basename(latestFile)}")
            try:
                success = clip.ReplaceClip(os.path.abspath(latestFile))
                if success:
                    try:
                        newName = os.path.basename(latestFile)
                        clip.SetClipProperty("Clip Name", newName)
                        updatedVersions.append(newName)
                    except Exception as e:
                        print(f"⚠️ Failed to update clip name for {filename}: {e}")
                else:
                    print(f"⚠️ ReplaceClip failed for {filename}")
            except Exception as e:
                print(f"❌ Error replacing clip {filename}: {e}")
        else:
            print(f"No newer version found for {filename}")

    return updatedVersions

def main():
    print(f"\n{scriptVersion} script started")
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    proj = resolve.GetProjectManager().GetCurrentProject()
    tl = proj.GetCurrentTimeline()
    mp = proj.GetMediaPool()
    root = mp.GetRootFolder()
    newBin = mp.AddSubFolder(root, ts.replace(":", "-"))
    mp.SetCurrentFolder(newBin)

    if not tl:
        print("\n❌ No active timeline.")
        return

    aaf_path = os.path.join(os.getenv('TEMP','.'), f"{tl.GetName()}_{ts.replace(' ', '_').replace(':', '-')}.aaf")
    ok = tl.Export(aaf_path, resolve.EXPORT_AAF, resolve.EXPORT_AAF_NEW)
    if not ok:
        print("\n❌ AAF export failed")
        return

    originalTrackCount = tl.GetTrackCount("video")

    importOpts = {"insertAdditionalTracks": True}
    ok = tl.ImportIntoTimeline(aaf_path, importOpts)
    if not ok:
        print("\n❌ AAF import failed")
        return

    newTrackCount = tl.GetTrackCount("video")

    for i in range(originalTrackCount + 1, newTrackCount + 1):
        try:
            tl.SetTrackName("video", i, ts)
        except Exception as e:
            print(f"⚠️ Failed to rename video track {i}: {e}")

    updatedVersions = updateImportedClips()

    if updatedVersions:
        print(f"\n{ts}\n✅ These versions were updated successfully in timeline '{tl.GetName()}':\n")
        for name in updatedVersions:
            print(f"🆕 {name}")
        print("\nScript End\n------------")
    else:
        print(f"\n{ts}\n🚫 No clips were updated in timeline '{tl.GetName()}':")
        print("\nScript End\n------------")

if __name__ == "__main__":
    main()
