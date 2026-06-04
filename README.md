# Dyson Sphere Program Smart Translation & Injection Suite

This repository contains a professional, automated localization tool suite tailored specifically for **Dyson Sphere Program**. It handles `UTF-16 LE` locale files, protects formatting tags/braced variables, performs high-quality Arabic text reshaping and BiDi direction reversal for Unity, manages a smart translation cache, and automates safe injection with rolling backups and rollback capability.

---

## 🎮 For Players (Translation Only)
If you are a player and just want to play the game in Arabic:
1. Go to the **[Releases](https://github.com/ishak10123/dsp-arabic-translation/releases)** page.
2. Download the latest `dsp-arabic-translation-v1.0.0.zip` file.
3. Extract it and follow the simple instructions in [README_PLAYERS.md](README_PLAYERS.md) to install it.

---

## 🚀 For Developers & Contributors (Full Code Suite)
If you want to modify the translation scripts, customize the translation memory database, or build new translations:

### 1. Start the Translation Process
To begin translating the game files from English to Arabic, you can use the double-click batch shortcut or run the python command directly:

* **Using the Shortcut Batch File (Windows):**
  * Double-click **`1_translate.bat`** in the project directory.
* **Using Command Line (Python):**
  * Open your terminal in the project directory and run:
    ```bash
    python translate_dsp.py
    ```
  * **Automated Full Translation (Non-Interactive):**
    If you want to run the full translation completely automatically without selecting menu options:
    ```powershell
    "2" | python translate_dsp.py
    ```

### 2. Inject Translations into the Game
Once translation is completed, you need to copy the files into your Dyson Sphere Program game installation directory and register Arabic as a valid game locale:

* **Using the Shortcut Batch File (Windows):**
  * Double-click **`2_inject.bat`** in the project directory.
* **Using Command Line (Python):**
  * Open your terminal in the project directory and run:
    ```bash
    python inject_translations.py
    ```
  * **Automated Injection (Non-Interactive):**
    To run the injection process automatically:
    ```powershell
    "1" | python inject_translations.py
    ```

---

## 🛠️ Tool Suite Features

### 1. Smart Translation Cache (`translation_cache.json`)
The script uses a translation database (`translation_cache.json`) to skip previously translated sentences, which speeds up subsequent runs, reduces translation API calls, and allows you to manually correct translations in clean, readable Arabic.

### 2. Formatting & Variable Protection
The localization files in Dyson Sphere Program contain variables and HTML styling tags:
* **Braced variables:** `{0}`, `{1}`, `{name}`, etc.
* **HTML formatting tags:** `<color=#FFFFFF>`, `</color>`, `<i>`, `</i>`, `<size=22>`, etc.
* **Escaped control codes:** `\\r\\n`, `\\n`, etc.

The translator automatically replaces these tags with safe placeholders (`XYZT_#`) before calling the translation API. The tags are then restored back to their exact original positions post-translation.

### 3. Arabic Text Reshaping & BiDi Reversal
Unity text renderers do not shape Arabic characters correctly by default (resulting in detached and backwards characters). 
* Our translation engine keeps **clean, readable Arabic in the cache** (`translation_cache.json`).
* It automatically reshapes (connects the letters) and reverses (RTL layout) the Arabic text **only when exporting to the final game files** under `/ar`. This ensures perfect rendering inside Dyson Sphere Program while keeping your source database perfectly clean.

### 4. Automatic Backup & Rollback
* **Auto-Backup:** The injector automatically copies your original vanilla game files (`Header.txt` and any existing locale files) into the `backup/` directory before overwriting them.
* **Auto-Registration:** The injector updates the game's `Locale/Header.txt` and adds the Arabic locale registration under LCID `1025` so it shows up in settings.
* **Safe Revert/Rollback:** If you want to uninstall the translation and restore the game to pure vanilla:
  * Run the injector script (or double-click `2_inject.bat`).
  * Choose Option **`2`** (Revert / Restore original game files).

---

## 📂 File Architecture

* **`/en`**: The English source locale files copied from the game (`C:\game\Dyson.Sphere.Program\Locale\1033`).
* **`/ar`**: The generated Arabic translation files ready for injection.
* **`/backup`**: Stores the original vanilla game files before injection.
* **`translate_dsp.py`**: Core translation script.
* **`inject_translations.py`**: Safe injector and rollback utility.
* **`translation_cache.json`**: Standard clean Arabic translation database.
