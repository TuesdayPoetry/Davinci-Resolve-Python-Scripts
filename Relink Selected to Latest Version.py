import os
import re
from datetime import datetime
# import DaVinciResolveScript as dvr_script

# --- SWITCHES ---
IGNORE_NON_VIDEO_FILES = True

# --- VIDEO FILE EXTENSIONS TO INCLUDE ---
VIDEO_EXTENSIONS = {'.mov', '.mp4', '.mxf', '.avi', '.mpg', '.mpeg', '.r3d', '.mkv', '.webm', 'jpg', '.jpeg', '.png', '.exr'}

try:
    scriptName = os.path.basename(__file__)
except NameError:
    scriptName = "Relink Selected to Latest Version.py"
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
    print("\nThis will relink selected clips with the latest version number in their respective directories\n")

    # resolve = dvr_script.scriptapp("Resolve")
    versionStr = resolve.GetVersion()
    if isinstance(versionStr, str):
        majorVersion = int(versionStr.split('.')[0])
    else:
        majorVersion = int(versionStr[0])

    if majorVersion < 19:
        print("\nThis script uses features that are not available in this version of DaVinci Resolve.\nConsider updating to version 19 or higher.")
        print("\nScript End\n------------")
        return

    projectManager = resolve.GetProjectManager()
    project = projectManager.GetCurrentProject()
    mediaPool = project.GetMediaPool()
    selectedClips = mediaPool.GetSelectedClips()

    if not selectedClips:
        print("\n❌ No clips selected.")
        print("\nScript End\n------------")
        return

    print(f"{len(selectedClips)} selected clip(s) found. Updating to latest versions...\n")

    updatedVersions = []

    for clip in selectedClips:
        filePath = clip.GetClipProperty("File Path")
        if not filePath:
            print(f"⏩ Skipping clip: No file path for {clip.GetName()}")
            continue

        ext = os.path.splitext(filePath)[1].lower()
        if IGNORE_NON_VIDEO_FILES and ext not in VIDEO_EXTENSIONS:
            print(f"⏩ Skipping non-video file: {os.path.basename(filePath)}")
            continue

        directory = os.path.dirname(filePath)
        filename = os.path.basename(filePath)
        name, _ = os.path.splitext(filename)

        versionMatch = re.match(r'(.*)_v\d{1,4}', name)
        if not versionMatch:
            continue

        baseName = versionMatch.group(1)
        latestFile = findLatestVersionFile(directory, baseName, ext[1:])  # pass ext without dot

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
                    print(f"⚠️ Update version failed for {filename}")
            except Exception as e:
                print(f"❌ Error during Replace Clip for {filename}: {e}")
        else:
            print(f"No newer version found for {filename}")

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    if updatedVersions:
        print(f"\n{timestamp}\n✅ These versions were updated successfully in Resolve project '{project.GetName()}':\n")
        for name in updatedVersions:
            print(f"🆕 {name}")
        print("\nScript End\n------------")
    else:
        print(f"\n{timestamp}\n🚫 No clips were updated in Resolve project '{project.GetName()}'")
        print("\nScript End\n------------")

if __name__ == "__main__":
    main()