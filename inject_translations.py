import os
import sys
import shutil
import re

# Configure terminal output encoding to UTF-8
if sys.platform.startswith('win'):
    import codecs
    try:
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'replace')
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'replace')
    except AttributeError:
        pass

DEFAULT_GAME_PATH = r"C:\game\Dyson.Sphere.Program"
BACKUP_DIR = "backup"
PROJECT_AR_DIR = "ar"
OVERRIDE_LCID = "1036" # French is officially supported in UI, we override it with Arabic

def detect_game_locale_path():
    # 1. Check default path
    default_locale_path = os.path.join(DEFAULT_GAME_PATH, "Locale")
    if os.path.exists(default_locale_path):
        return default_locale_path

    # 2. Check registry for Steam installation path of Dyson Sphere Program if on Windows
    if sys.platform.startswith('win'):
        import winreg
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam")
            steam_path, _ = winreg.QueryValueEx(key, "SteamPath")
            winreg.CloseKey(key)
            if steam_path:
                steam_path = steam_path.replace("/", "\\")
                steam_locale_path = os.path.join(steam_path, "steamapps", "common", "Dyson Sphere Program", "Locale")
                if os.path.exists(steam_locale_path):
                    return steam_locale_path
        except WindowsError:
            pass

    # 3. Check common installation drives
    drives = ["C", "D", "E", "F", "G"]
    common_subs = [
        r"game\Dyson.Sphere.Program\Locale",
        r"Program Files (x86)\Steam\steamapps\common\Dyson Sphere Program\Locale",
        r"Program Files\Steam\steamapps\common\Dyson Sphere Program\Locale",
        r"SteamLibrary\steamapps\common\Dyson Sphere Program\Locale",
        r"Steam\steamapps\common\Dyson Sphere Program\Locale"
    ]
    for drive in drives:
        for sub in common_subs:
            test_path = f"{drive}:\\{sub}"
            if os.path.exists(test_path):
                return test_path

    return None

def register_arabic_in_header(header_path):
    print(f"[HEADER] Registering Arabic override (French 1036) in: {header_path}")
    
    if not os.path.exists(header_path):
        print(f"[HEADER ERROR] Header file not found at {header_path}")
        return False
        
    try:
        # Header.txt is UTF-16 encoded
        with open(header_path, "r", encoding="utf-16") as f:
            content = f.read()
    except Exception as e:
        print(f"[HEADER ERROR] Failed to read Header.txt: {e}")
        return False
        
    target = "1036,Français,fr-FR,fr,1033,0"
    replacement = "1036,\ufe94\ufef4\ufe91\ufeae\ufecc\ufedf\ufe8d,ar-SA,ar,1033,0"
    
    if target in content:
        try:
            content = content.replace(target, replacement)
            with open(header_path, "w", encoding="utf-16") as f:
                f.write(content)
            print("[HEADER SUCCESS] Replaced French (1036,Français) with Arabic (العربية) in Header.txt")
            return True
        except Exception as e:
            print(f"[HEADER ERROR] Failed to write Header.txt: {e}")
            return False
    elif replacement in content:
        print("[HEADER] Arabic override is already registered in Header.txt.")
        return True
    else:
        print("[HEADER ERROR] Could not find the standard French line in Header.txt to override.")
        return False

def set_arabic_in_registry():
    if not sys.platform.startswith('win'):
        return
    import winreg
    path = r"Software\Youthcat Studio\Dyson Sphere Program"
    try:
        key_read = winreg.OpenKey(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_READ)
        idx = 0
        lang_key_name = None
        while True:
            try:
                name, val, val_type = winreg.EnumValue(key_read, idx)
                if name.startswith("language_h"):
                    lang_key_name = name
                    break
                idx += 1
            except OSError:
                break
        winreg.CloseKey(key_read)
        
        if lang_key_name:
            key_write = winreg.OpenKey(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_WRITE)
            # Set to 1036 (French/Arabic override LCID)
            winreg.SetValueEx(key_write, lang_key_name, 0, winreg.REG_DWORD, 1036)
            winreg.CloseKey(key_write)
            print(f"[REGISTRY] Set {lang_key_name} to 1036 (French/Arabic override). The game will launch directly in Arabic!")
        else:
            key_write = winreg.OpenKey(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_WRITE)
            winreg.SetValueEx(key_write, "language_h1730749655", 0, winreg.REG_DWORD, 1036)
            winreg.CloseKey(key_write)
            print("[REGISTRY] Created language_h1730749655 and set it to 1036 (Arabic).")
    except Exception as e:
        print(f"[REGISTRY WARN] Failed to write language setting to registry: {e}")

def restore_default_in_registry():
    if not sys.platform.startswith('win'):
        return
    import winreg
    path = r"Software\Youthcat Studio\Dyson Sphere Program"
    try:
        key_read = winreg.OpenKey(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_READ)
        idx = 0
        lang_key_name = None
        while True:
            try:
                name, val, val_type = winreg.EnumValue(key_read, idx)
                if name.startswith("language_h"):
                    lang_key_name = name
                    break
                idx += 1
            except OSError:
                break
        winreg.CloseKey(key_read)
        
        if lang_key_name:
            key_write = winreg.OpenKey(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_WRITE)
            winreg.SetValueEx(key_write, lang_key_name, 0, winreg.REG_DWORD, 0)
            winreg.CloseKey(key_write)
            print(f"[REGISTRY] Reverted {lang_key_name} to 0 (Default).")
    except Exception as e:
        print(f"[REGISTRY WARN] Failed to revert language setting in registry: {e}")

def inject_translations(locale_path):
    print("\n[START] Starting Backup & Injection process...")
    os.makedirs(BACKUP_DIR, exist_ok=True)
    
    # 1. Backup and update Header.txt
    game_header_path = os.path.join(locale_path, "Header.txt")
    backup_header_path = os.path.join(BACKUP_DIR, "Header.txt")
    
    if os.path.exists(game_header_path):
        if not os.path.exists(backup_header_path):
            try:
                shutil.copy2(game_header_path, backup_header_path)
                print(f"[BACKUP] Backed up original Header.txt to: {backup_header_path}")
            except Exception as e:
                print(f"[WARN] Failed to backup Header.txt: {e}")
        register_arabic_in_header(game_header_path)
    else:
        print(f"[ERROR] Game Header.txt not found at: {game_header_path}")
        return
        
    # 2. Inject Arabic translation files into Locale/1036 (French override folder)
    game_ar_dir = os.path.join(locale_path, "1036")
    backup_ar_dir = os.path.join(BACKUP_DIR, "1036")
    
    # Check if we have files in /ar to inject
    if not os.path.exists(PROJECT_AR_DIR) or not os.listdir(PROJECT_AR_DIR):
        print(f"[ERROR] No translated files found in project '{PROJECT_AR_DIR}' folder! Run translation first.")
        return
        
    # Backup original French files if they exist (only once)
    if os.path.exists(game_ar_dir) and not os.path.exists(backup_ar_dir):
        try:
            shutil.copytree(game_ar_dir, backup_ar_dir)
            print(f"[BACKUP] Backed up original French 1036 files to: {backup_ar_dir}")
        except Exception as e:
            print(f"[WARN] Failed to backup French 1036 files: {e}")
            
    # Create target game directory if it doesn't exist
    os.makedirs(game_ar_dir, exist_ok=True)
    
    injected_count = 0
    for filename in os.listdir(PROJECT_AR_DIR):
        if filename.endswith(".txt"):
            src_file = os.path.join(PROJECT_AR_DIR, filename)
            dest_file = os.path.join(game_ar_dir, filename)
            
            try:
                shutil.copy2(src_file, dest_file)
                print(f"[INJECTED] Copied translation: {PROJECT_AR_DIR}/{filename} -> Locale/1036/{filename}")
                injected_count += 1
            except Exception as e:
                print(f"[ERROR] Failed to inject {filename}: {e}")
                
    print(f"\n[COMPLETE] Injected {injected_count} files into the game folder.")
    set_arabic_in_registry()
    print("You can now start Dyson Sphere Program and play in Arabic! (French is overridden with Arabic)")

def revert_translations(locale_path):
    print("\n[START] Starting Revert / Restore process...")
    
    # 1. Restore Header.txt
    game_header_path = os.path.join(locale_path, "Header.txt")
    backup_header_path = os.path.join(BACKUP_DIR, "Header.txt")
    
    if os.path.exists(backup_header_path):
        try:
            shutil.copy2(backup_header_path, game_header_path)
            print("[RESTORED] Restored original vanilla Header.txt")
        except Exception as e:
            print(f"[ERROR] Failed to restore Header.txt: {e}")
            
    # 2. Restore Locale/1036 folder
    game_ar_dir = os.path.join(locale_path, "1036")
    backup_ar_dir = os.path.join(BACKUP_DIR, "1036")
    
    if os.path.exists(backup_ar_dir):
        try:
            if os.path.exists(game_ar_dir):
                shutil.rmtree(game_ar_dir)
            shutil.copytree(backup_ar_dir, game_ar_dir)
            print("[RESTORED] Restored original French 1036 files completely.")
        except Exception as e:
            print(f"[ERROR] Failed to restore French 1036 files: {e}")
            
    restore_default_in_registry()
    print("\n[COMPLETE] Reverted game localization back to vanilla state.")

def main():
    print("=" * 60)
    print("Dyson Sphere Program Translation Injector & Rollback Tool")
    print("=" * 60)
    
    locale_path = detect_game_locale_path()
    
    if not locale_path:
        print("\n[WARN] Dyson Sphere Program 'Locale' directory could not be auto-detected!")
        print("Please enter the absolute path to your Dyson Sphere Program installation or Locale folder")
        print(r"Example: C:\game\Dyson.Sphere.Program\Locale")
        try:
            user_path = input("\nPath: ").strip()
            # Clean quotes if user dragged and dropped
            user_path = user_path.strip('\"\'')
            if user_path:
                if os.path.basename(user_path).lower() != "locale":
                    # If they pointed to game root, append Locale
                    test_locale = os.path.join(user_path, "Locale")
                    if os.path.exists(test_locale):
                        locale_path = test_locale
                    elif os.path.exists(user_path):
                        locale_path = user_path
                else:
                    if os.path.exists(user_path):
                        locale_path = user_path
                        
            if not locale_path or not os.path.exists(locale_path):
                print("[ERROR] Provided path does not exist or is invalid!")
                input("\nPress Enter to exit...")
                return
        except Exception as e:
            print(f"[ERROR] Invalid input: {e}")
            input("\nPress Enter to exit...")
            return
            
    print(f"[INFO] Target Locale Path: {locale_path}")
    print("\nSelect Action:")
    print("1. Inject Translations (Backup and copy Arabic translations to game)")
    print("2. Revert / Restore original game files (Uninstall translations)")
    print("3. Exit")
    
    try:
        choice = input("\nEnter choice (1-3): ").strip()
    except KeyboardInterrupt:
        print("\nExiting.")
        return
        
    if choice == '1':
        inject_translations(locale_path)
    elif choice == '2':
        revert_translations(locale_path)
    else:
        print("Exiting.")
        
    input("\nPress Enter to close...")

if __name__ == "__main__":
    main()
