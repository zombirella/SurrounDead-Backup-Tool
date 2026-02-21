import os
import winreg
import re
import datetime
import zipfile
import time

def get_steam_install_path():
    try:
        # Attempt 1: 64-bit Windows
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam")
        path, _ = winreg.QueryValueEx(key, "InstallPath")
        return path
    except FileNotFoundError:
        try:
            # Attempt 2: 32-bit Windows
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Valve\Steam")
            path, _ = winreg.QueryValueEx(key, "InstallPath")
            return path
        except FileNotFoundError:
            return None

def get_steam_library_folders(steam_path):
    libraries = [steam_path] # The main installation path is always a library
    vdf_path = os.path.join(steam_path, "steamapps", "libraryfolders.vdf")
    
    if os.path.exists(vdf_path):
        with open(vdf_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            # Find all entries matching the pattern "path" "D:\\SteamLibrary"
            matches = re.finditer(r'"path"\s+"([^"]+)"', content, re.IGNORECASE)
            for match in matches:
                lib_path = match.group(1).replace(r'\\\\', '\\') # Resolve VDF escaping
                if lib_path not in libraries:
                    libraries.append(lib_path)
    return libraries

def find_surroundead_manifest(libraries):
    target_manifest = "appmanifest_1645820.acf"
    for lib in libraries:
        manifest_path = os.path.join(lib, "steamapps", target_manifest)
        if os.path.exists(manifest_path):
            return manifest_path
    return None

def find_surroundead_savegames():
    local_appdata = os.environ.get('LOCALAPPDATA')
    if not local_appdata:
        return None
        
    save_dir = os.path.join(local_appdata, "SurrounDead", "Saved", "SaveGames")
    if os.path.exists(save_dir) and os.path.isdir(save_dir):
        return save_dir
    return None

def main():
    print("=" * 60)
    print("      SurrounDead Backup Tool - by Antigravity")
    print("=" * 60)
    print("\nScanning for game files...")
    
    # 1. Look for the Steam Path
    steam_path = get_steam_install_path()
    if not steam_path:
        print("\n[ERROR] Steam installation path could not be found in the Windows Registry.")
        input("Press Enter to exit...")
        return
        
    print(f"[OK] Steam located at: {steam_path}")
    
    # 2. Extract all Steam Libraries
    libraries = get_steam_library_folders(steam_path)
    print(f"[OK] Found {len(libraries)} Steam library folder(s):")
    for lib in libraries:
        print(f"     -> {lib}")
        
    # 3. Look for the game manifest (Game-ID 1645820)
    manifest_path = find_surroundead_manifest(libraries)
    if not manifest_path:
        print("\n[ERROR] 'appmanifest_1645820.acf' could not be found in any library.")
        print("Is SurrounDead currently installed via Steam?")
        input("Press Enter to exit...")
        return
        
    print(f"[OK] Manifest located at: {manifest_path}")
    
    # 4. Look for the SaveGames folder
    save_dir = find_surroundead_savegames()
    if not save_dir:
        print(f"\n[ERROR] SaveGames directory not found.")
        print("Have you launched the game and created a save file yet?")
        input("Press Enter to exit...")
        return
        
    print(f"[OK] SaveGames located at: {save_dir}")
    
    # 5. Pack the Backup
    workspace_dir = os.path.dirname(os.path.abspath(__file__))
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    zip_filename = f"SurrounDead_Backup_{timestamp}.zip"
    zip_filepath = os.path.join(workspace_dir, zip_filename)
    
    print(f"\nCreating backup archive...")
    
    try:
        with zipfile.ZipFile(zip_filepath, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # 5a. Add the manifest file
            zipf.write(manifest_path, arcname=os.path.basename(manifest_path))
            print(f" [+] Added: {os.path.basename(manifest_path)}")
            
            # 5b. Add the SaveGames (preserving the directory structure: SaveGames/...)
            file_count = 0
            for root, dirs, files in os.walk(save_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    # Build relative path to avoid packaging the entire absolute 'C:\Users\...' directory tree
                    rel_path = os.path.relpath(file_path, os.path.dirname(save_dir))
                    zipf.write(file_path, arcname=rel_path)
                    file_count += 1
            
            print(f" [+] Added: {file_count} Savegame file(s)")
            
        print("\n" + "=" * 60)
        print(" SUCCESS! Backup created successfully.")
        print("=" * 60)
        print(f"File location: {zip_filepath}")
        
    except Exception as e:
        print(f"\n[ERROR] An unexpected error occurred while creating the backup:\n{e}")
        
    print("\nThis window will close in 5 seconds...")
    time.sleep(5)

if __name__ == "__main__":
    main()
