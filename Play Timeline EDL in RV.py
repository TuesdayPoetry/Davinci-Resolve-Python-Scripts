import os
import subprocess
# import DaVinciResolveScript as dvr_script

IGNORE_AUDIO_TRACKS = True
RV_PATH = "C:\\Program Files\\ShotGrid\\RV-2022.3.1\\bin\\rv.exe"

try:
    scriptName = os.path.basename(__file__)
except NameError:
    scriptName = "Play Timeline EDL in RV.py"
scriptVersion = f"{scriptName} v1.0"

def main():
    print("\nPlay Timeline EDL in RV script started")
    print("\nThis will create an EDL of the current timeline and open it in RV\n")
    
    versionStr = resolve.GetVersion()
    if isinstance(versionStr, str):
        majorVersion = int(versionStr.split('.')[0])
    else:
        majorVersion = int(versionStr[0])

    if majorVersion < 19:
        print("\nThis script uses features that are not available in this version of DaVinci Resolve.\nConsider updating to version 19 or higher.")
        print("\nScript End\n------------")
        return

    if not os.path.exists(RV_PATH):
        print(f"\n❌ RV not found at path: {RV_PATH}")
        return

    # resolve = dvr_script.scriptapp("Resolve")
    projectManager = resolve.GetProjectManager()
    project = projectManager.GetCurrentProject()
    timeline = project.GetCurrentTimeline()

    if not timeline:
        print("⚠️ No active timeline.")
        return

    # Build EDL file path in temp folder
    edlPath = os.path.join(os.getenv("TEMP"), f"{timeline.GetName()}.edl")

    # Export EDL - exportType 1 = EDL (may vary by Resolve version)
    try:
        success = timeline.ExportTimeline(edlPath, 1, 0)  # exportType=1 (EDL), exportSubtype=0 (default)
        if not success:
            print(f"❌ Failed to export EDL")
            return
    except Exception as e:
        print(f"❌ Exception exporting EDL: {e}")
        return

    if not os.path.exists(edlPath):
        print(f"❌ EDL file not created at {edlPath}")
        return

    try:
        subprocess.Popen([RV_PATH, edlPath])
        print(f"\n✅ Launched RV with EDL: {edlPath}")
    except Exception as e:
        print(f"❌ Failed to launch RV: {e}")

if __name__ == "__main__":
    main()
