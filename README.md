# SurrounDead Intelligent Backup Tool

A lightweight, standalone Python script that automatically locates and safely backs up your SurrounDead save games and Steam manifest files.

Since SurrounDead currently does not natively support Steam Cloud saves, this tool helps prevent data loss and enables safe switching between the Stable and Experimental branches.

## Features
- **Zero Configuration**: Automatically scans the Windows Registry to find your Steam installation.
- **Multi-Drive Scanning**: Intelligently parses `libraryfolders.vdf` to locate Steam libraries across all storage drives (`C:`, `D:`, etc.).
- **Smart Data Extraction**: Gathers both your hidden `%LOCALAPPDATA%` `SaveGames` folder and the critical `appmanifest_1645820.acf` file.
- **One-Click Backup**: Packages everything into a neatly timestamped `.zip` archive right next to the script.

## Why backup the AppManifest?
The `appmanifest` file acts as Steam's memory for the game's current build version. 
If you simply restore a savegame from the *Stable* version while Steam believes the *Experimental* branch is installed, Steam will often immediately try to overwrite your game files. Restoring the manifest alongside your savegames prevents unwanted automatic updates and version mismatches.

## How to use
1. Download the `surroundead_backup.py` script.
2. Double-click the script to run it.
   - *Note: You must have Python installed on your system.*
3. A terminal window will open, displaying the discovery process.
4. Within seconds, a new `.zip` archive (e.g., `SurrounDead_Backup_2026-02-21_14-30-00.zip`) will be created in the same folder as the script.

## Requirements
- Windows OS
- Python 3.x

## License
This project is licensed under the MIT License - see the LICENSE file for details.
