import os
import subprocess
# import DaVinciResolveScript as dvr_script

# --- SWITCHES ---
RECURSE_SUB_BINS = False
IGNORE_NON_VIDEO_FILES = True

# --- VIDEO FILE EXTENSIONS TO INCLUDE ---
VIDEO_EXTENSIONS = {'.mov', '.mp4', '.mxf', '.avi', '.mpg', '.mpeg', '.r3d', '.mkv', '.webm', '.jpg', '.jpeg', '.png', '.exr'}

try:
    scriptName = os.path.basename(__file__)
except NameError:
    scriptName = "Play Bin in RV.py"
scriptVersion = f"{scriptName} v1.0"

# --- RV EXECUTABLE PATH (edit if needed) ---
RV_PATH = "C:\\Program Files\\ShotGrid\\RV-2022.3.1\\bin\\rv.exe"


def getClipsInBin(bin, recurse=False):
    clips = list(bin.GetClips().values())
    if recurse:
        for subBin in bin.GetSubBins():
            clips.extend(getClipsInBin(subBin, recurse=True))
    return clips


def getValidClipPaths(clips):
    paths = []
    for c in clips:
        path = c.GetClipProperty("File Path")
        if not path:
            print(f"⏩ Skipping clip: No file path for {c.GetName()}")
            continue
        ext = os.path.splitext(path)[1].lower()
        if IGNORE_NON_VIDEO_FILES and ext not in VIDEO_EXTENSIONS:
            print(f"⏩ Skipping non-video file: {c.GetName()}")
            continue
        paths.append(path)
    return sorted(paths)


def main():
    print(f"\n{scriptVersion} script started")
    print("\nThis will open all valid clips in the current bin in RV")

    if not os.path.exists(RV_PATH):
        print(f"\n❌ RV not found at path: {RV_PATH}")
        print("Please check the RV_PATH in the script and update it to the correct location.")
        print("\nScript End\n------------")
        return

    # resolve = dvr_script.scriptapp("Resolve")
    projectManager = resolve.GetProjectManager()
    project = projectManager.GetCurrentProject()
    mediaPool = project.GetMediaPool()
    currentBin = mediaPool.GetCurrentFolder()
    binClips = getClipsInBin(currentBin, recurse=RECURSE_SUB_BINS)

    if not binClips:
        print("\n⚠️ No clips found in the current bin.")
        print("\nScript End\n------------")
        return

    validPaths = getValidClipPaths(binClips)
    if not validPaths:
        print("\n⚠️ No valid clips found.")
        print("\nScript End\n------------")
        return

    try:
        subprocess.Popen([RV_PATH] + validPaths)
        print(f"\n✅ Launching RV with {len(validPaths)} clips...\n")
    except Exception as e:
        print(f"\n❌ Failed to launch RV: {e}")
    print("\nScript End\n------------")

if __name__ == "__main__":
    main()
