import os
import winreg
import re
import datetime
import zipfile
import time

def get_steam_install_path():
    try:
        # Versuch 1: 64-bit Windows
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam")
        path, _ = winreg.QueryValueEx(key, "InstallPath")
        return path
    except FileNotFoundError:
        try:
            # Versuch 2: 32-bit Windows
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Valve\Steam")
            path, _ = winreg.QueryValueEx(key, "InstallPath")
            return path
        except FileNotFoundError:
            return None

def get_steam_library_folders(steam_path):
    libraries = [steam_path] # Haupt-Pfad ist immer auch eine Bibliothek
    vdf_path = os.path.join(steam_path, "steamapps", "libraryfolders.vdf")
    
    if os.path.exists(vdf_path):
        with open(vdf_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            # Finde alle Eintraege nach dem Muster "path" "D:\\SteamLibrary"
            matches = re.finditer(r'"path"\s+"([^"]+)"', content, re.IGNORECASE)
            for match in matches:
                lib_path = match.group(1).replace(r'\\\\', '\\') # VDF Escaping auflösen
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
    print("\nSuche nach Spieldaten...")
    
    # 1. Steam Path suchen
    steam_path = get_steam_install_path()
    if not steam_path:
        print("\n[FEHLER] Steam konnte in der Windows-Registry nicht gefunden werden.")
        input("Drücke Enter zum Beenden...")
        return
        
    print(f"[OK] Steam gefunden: {steam_path}")
    
    # 2. Alle Steam Bibliotheken auslesen
    libraries = get_steam_library_folders(steam_path)
    print(f"[OK] {len(libraries)} Steam-Bibliothek(en) gefunden:")
    for lib in libraries:
        print(f"     -> {lib}")
        
    # 3. Das Manifest suchen (die 1645820 Game-ID)
    manifest_path = find_surroundead_manifest(libraries)
    if not manifest_path:
        print("\n[FEHLER] appmanifest_1645820.acf konnte in keiner Bibliothek gefunden werden.")
        print("Ist SurrounDead ueber Steam installiert?")
        input("Drücke Enter zum Beenden...")
        return
        
    print(f"[OK] Manifest gefunden: {manifest_path}")
    
    # 4. SaveGames suchen
    save_dir = find_surroundead_savegames()
    if not save_dir:
        print(f"\n[FEHLER] SaveGames-Ordner nicht gefunden.")
        print("Hast du das Spiel schon einmal gestartet und gespeichert?")
        input("Drücke Enter zum Beenden...")
        return
        
    print(f"[OK] SaveGames gefunden: {save_dir}")
    
    # 5. Backup Packen
    workspace_dir = os.path.dirname(os.path.abspath(__file__))
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    zip_filename = f"SurrounDead_Backup_{timestamp}.zip"
    zip_filepath = os.path.join(workspace_dir, zip_filename)
    
    print(f"\nErstelle Backup-Archiv...")
    
    try:
        with zipfile.ZipFile(zip_filepath, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # 5a. Manifest einfügen
            zipf.write(manifest_path, arcname=os.path.basename(manifest_path))
            print(f" [+] Hinzugefügt: {os.path.basename(manifest_path)}")
            
            # 5b. SaveGames einfügen 
            # (Ordnerstruktur erhalten: SaveGames/...)
            file_count = 0
            for root, dirs, files in os.walk(save_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    # Den relativen Pfad bauen, damit er im Zip nicht C:\Users\... heißt
                    # Sondern nur "SaveGames/Datei.sav"
                    rel_path = os.path.relpath(file_path, os.path.dirname(save_dir))
                    zipf.write(file_path, arcname=rel_path)
                    file_count += 1
            
            print(f" [+] Hinzugefügt: {file_count} Savegame-Dateien")
            
        print("\n" + "=" * 60)
        print(" ERFOLG! Backup wurde erfolgreich erstellt.")
        print("=" * 60)
        print(f"Speicherort: {zip_filepath}")
        
    except Exception as e:
        print(f"\n[FEHLER] Beim Erstellen des Backups ist ein unerwarteter Fehler aufgetreten:\n{e}")
        
    print("\nDieses Fenster schliesst sich in 5 Sekunden...")
    time.sleep(5)

if __name__ == "__main__":
    main()
