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
    scriptName = "Relink Bin to Next Higher Version.py"
scriptVersion = f"{scriptName} v1.0"

def findNextHigherVersionFile(directory, baseName, ext, currentVersion):
    pattern = re.compile(rf'^{re.escape(baseName)}_v(\d{{1,4}})\.{re.escape(ext)}$', re.IGNORECASE)

    nextHigher = None
    nextHigherVersion = float('inf')

    for file in os.listdir(directory):
        match = pattern.match(file)
        if match:
            version = int(match.group(1))
            if currentVersion < version < nextHigherVersion:
                nextHigherVersion = version
                nextHigher = file

    if nextHigher:
        return os.path.join(directory, nextHigher)
    return None

def main():
    print(f"\n{scriptVersion} script started")
    print("\nThis will relink all clips in the open bin to the next higher version available in their directories\n")

    # resolve = dvr_script.scriptapp("Resolve")
    projectManager = resolve.GetProjectManager()
    project = projectManager.GetCurrentProject()
    mediaPool = project.GetMediaPool()
    currentBin = mediaPool.GetCurrentFolder()
    binClips = currentBin.GetClipList()
    binName = currentBin.GetName()

    if not binClips:
        print("\n❌ No clips found in the current bin.")
        print("\nScript End\n------------")
        return

    print(f"{len(binClips)} clip(s) found in bin '{binName}'. Updating to next higher versions...\n")

    updatedVersions = []

    for clip in binClips:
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

        versionMatch = re.match(r'(.*)_v(\d{1,4})', name)
        if not versionMatch:
            continue

        baseName = versionMatch.group(1)
        currentVersion = int(versionMatch.group(2))

        higherFile = findNextHigherVersionFile(directory, baseName, ext[1:], currentVersion)

        if higherFile:
            print(f"Upgrading: {filename}  ➤  {os.path.basename(higherFile)}")
            try:
                success = clip.ReplaceClip(os.path.abspath(higherFile))
                if success:
                    try:
                        newName = os.path.basename(higherFile)
                        clip.SetClipProperty("Clip Name", newName)
                        updatedVersions.append(newName)
                    except Exception as e:
                        print(f"⚠️ Failed to update clip name for {filename}: {e}")
                else:
                    print(f"⚠️ ReplaceClip failed for {filename}")
            except Exception as e:
                print(f"❌ Error during ReplaceClip for {filename}: {e}")
        else:
            print(f"No higher version found for {filename}")

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    if updatedVersions:
        print(f"\n{timestamp}\n✅ These clips were upgraded successfully in Resolve project '{project.GetName()}':\n")
        for name in updatedVersions:
            print(f"🆕 {name}")
        print("\nScript End\n------------")
    else:
        print(f"\n{timestamp}\n🚫 No clips were upgraded in Resolve project '{project.GetName()}'")
        print("\nScript End\n------------")

if __name__ == "__main__":
    main()
