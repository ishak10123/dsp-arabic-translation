import os
import sys
import re
import json
import time
import urllib.request
import urllib.parse
import arabic_reshaper
from bidi.algorithm import get_display

# Configure terminal output encoding to UTF-8
if sys.platform.startswith('win'):
    import codecs
    try:
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'replace')
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'replace')
    except AttributeError:
        pass

# Initialize Arabic Reshaper (Unity-compatible TrueType font shaping)
reshaper = arabic_reshaper.ArabicReshaper(
    arabic_reshaper.config_for_true_type_font(
        "C:\\Windows\\Fonts\\arial.ttf",
        arabic_reshaper.ENABLE_ALL_LIGATURES
    )
)

# Global cache for translations (clean Arabic)
cache = {}
cache_file = "translation_cache.json"

def load_cache():
    global cache
    if os.path.exists(cache_file):
        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                cache = json.load(f)
            print(f"[CACHE] Loaded {len(cache)} translations from cache.")
        except Exception as e:
            print(f"[CACHE WARN] Could not load cache: {e}. Starting fresh.")
    else:
        print("[CACHE] No cache file found. Starting fresh.")

def save_cache():
    temp_path = cache_file + ".tmp"
    try:
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(cache, f, ensure_ascii=False, indent=4)
        if os.path.exists(temp_path):
            os.replace(temp_path, cache_file)
    except Exception as e:
        print(f"[CACHE ERROR] Failed to save cache: {e}")

def contains_arabic(text):
    return bool(re.search(r'[\u0600-\u06FF]', text))

def translate_text(text, from_lang='en', to_lang='ar'):
    stripped = text.strip()
    if not stripped:
        return text
    
    # Check cache first
    if stripped in cache:
        return cache[stripped]
    
    # If the text has no alphabetical characters, don't translate
    if not re.search(r'[a-zA-Z]', stripped):
        cache[stripped] = stripped
        return stripped

    url = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=" + from_lang + "&tl=" + to_lang + "&dt=t&q=" + urllib.parse.quote(stripped)
    
    max_retries = 3
    sleep_time = 2.0
    for attempt in range(1, max_retries + 1):
        try:
            req = urllib.request.Request(
                url, 
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            )
            with urllib.request.urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode('utf-8'))
                translated = "".join([segment[0] for segment in data[0] if segment[0]])
                
                # Save to cache
                cache[stripped] = translated
                return translated
        except Exception as e:
            print(f"\n[WARN] Translation attempt {attempt}/{max_retries} failed: {e}")
            if attempt < max_retries:
                time.sleep(sleep_time)
                sleep_time *= 2
            else:
                return None

# Reshapes and reverses Arabic text segments for Unity LTR renderer, preserving HTML/braces
def reshape_and_bidi_text(text):
    if not text or not contains_arabic(text):
        return text
    
    # Split text into tags ({0}, <color=red>, \r\n) and normal text parts
    tag_regex = re.compile(r'(\{[^}]+\}|<[^>]+>|\\r\\n|\\n)')
    parts = tag_regex.split(text)
    
    processed_parts = []
    for part in parts:
        if tag_regex.match(part):
            # Keep tags exactly as they are
            processed_parts.append(part)
        else:
            if contains_arabic(part):
                # Shape and reverse Arabic characters
                reshaped = reshaper.reshape(part)
                bidi_text = get_display(reshaped)
                processed_parts.append(bidi_text)
            else:
                processed_parts.append(part)
                
    return "".join(processed_parts)

def process_value(value):
    if not value or not value.strip():
        return value
        
    # If it already contains Arabic, it's pre-translated, just reshape/reverse
    if contains_arabic(value):
        return reshape_and_bidi_text(value)

    # Tag patterns to mask during translation:
    # 1. Curly braced variables: {0}, {name}
    # 2. HTML styling tags: <color=...>, </color>, <i>, </i>, <size=...>, </size>
    # 3. Newline characters: \r\n, \n
    tag_regex = re.compile(r'(\{[^}]+\}|<[^>]+>|\\r\\n|\\n)')
    parts = tag_regex.split(value)
    
    original_tags = {}
    placeholders_parts = []
    
    # Mask tags with safe placeholders (XYZT_#) for Google Translate
    placeholder_count = 0
    for part in parts:
        if tag_regex.match(part):
            placeholder = f"XYZT_{placeholder_count}"
            original_tags[placeholder_count] = part
            placeholders_parts.append(placeholder)
            placeholder_count += 1
        else:
            placeholders_parts.append(part)
            
    text_to_translate = "".join(placeholders_parts)
    
    # Translate clean text
    translated_text = translate_text(text_to_translate)
    if not translated_text:
        print(f"\n[ERROR] Failed to translate: '{text_to_translate[:40]}...'")
        return value  # Fallback to original
        
    # Standardize translation output placeholders (removing engine-introduced spaces around XYZT)
    translated_text = re.sub(r'[xX][yY][zZ][tT]\s*_\s*(\d+)', r'XYZT_\1', translated_text)
    
    # Restore original tags
    split_regex = re.compile(r'(XYZT_\d+)')
    trans_parts = split_regex.split(translated_text)
    
    final_parts = []
    for part in trans_parts:
        if part.startswith("XYZT_"):
            try:
                tag_idx = int(part.split("_")[1])
                original_tag = original_tags[tag_idx]
                final_parts.append(original_tag)
            except Exception:
                final_parts.append(part)
        else:
            final_parts.append(part)
            
    reassembled_text = "".join(final_parts)
    
    # Shape and reverse Arabic for Unity LTR rendering
    return reshape_and_bidi_text(reassembled_text)

def parse_and_translate_file(src_path, dest_path, dry_run=False, limit=10):
    print(f"\n[PROCESSING] File: {src_path} -> {dest_path}")
    
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    
    translated_lines = []
    
    try:
        # Dyson Sphere Program uses UTF-16 LE encoding
        with open(src_path, "r", encoding="utf-16") as f:
            lines = f.readlines()
    except Exception as e:
        print(f"[ERROR] Could not read file {src_path}: {e}")
        return
        
    total_lines = len(lines)
    translated_count = 0
    
    # Strict regex for parsing DSP localization line: Key \t+ PriorityNumber \t+ Value
    line_regex = re.compile(r"^(.*?)\t+(\d+)\t+(.*)$")
    
    for idx, line in enumerate(lines, 1):
        stripped = line.rstrip('\r\n')
        
        # Preserve empty lines
        if not stripped:
            translated_lines.append(line)
            continue
            
        m = line_regex.match(stripped)
        if m:
            key = m.group(1)
            priority = m.group(2)
            val = m.group(3)
            
            # Apply limit if dry run is active
            if dry_run and translated_count >= limit:
                translated_lines.append(f"{key}\t\t{priority}\t{val}\n")
                continue
                
            print(f"\rTranslating key {translated_count + 1} ({idx}/{total_lines})...", end="", flush=True)
            
            # Translate, shape, and reverse the value
            translated_val = process_value(val)
            translated_lines.append(f"{key}\t\t{priority}\t{translated_val}\n")
            translated_count += 1
            
            # Periodic cache saving
            if translated_count % 10 == 0:
                save_cache()
        else:
            # If line doesn't match standard schema, preserve it exactly
            translated_lines.append(line)
            
    print(f"\n[DONE] Processed {translated_count} keys in {src_path}")
    save_cache()
    
    # Save the output file in UTF-16 LE encoding
    temp_dest = dest_path + ".tmp"
    try:
        with open(temp_dest, "w", encoding="utf-16") as f:
            f.writelines(translated_lines)
        if os.path.exists(temp_dest):
            os.replace(temp_dest, dest_path)
        print(f"[SUCCESS] Saved translation to {dest_path}")
    except Exception as e:
        print(f"[ERROR] Failed to save {dest_path}: {e}")

def main():
    print("=" * 60)
    print("Dyson Sphere Program Smart Translation Tool (Arabic)")
    print("=" * 60)
    
    load_cache()
    
    workspace_en = "en"
    workspace_ar = "ar"
    
    if not os.path.exists(workspace_en):
        print(f"[ERROR] English source folder '{workspace_en}' not found. Run this from project root.")
        return
        
    print("\nSelect translation mode:")
    print("1. Dry-Run (Translate first 5 keys of creation.txt to test system)")
    print("2. Translate ALL game files completely")
    print("3. Translate a specific file")
    print("4. Exit")
    
    try:
        choice = input("\nEnter your choice (1-4): ").strip()
    except KeyboardInterrupt:
        print("\nExiting.")
        return
        
    all_files = []
    for file in os.listdir(workspace_en):
        if file.endswith(".txt") and file != "Header.txt":
            all_files.append(file)
                
    if choice == '1':
        target_file = "creation.txt"
        if target_file in all_files:
            src = os.path.join(workspace_en, target_file)
            dest = os.path.join(workspace_ar, target_file)
            parse_and_translate_file(src, dest, dry_run=True, limit=5)
        else:
            print("[ERROR] creation.txt not found in workspace!")
            
    elif choice == '2':
        print(f"\n[START] Translating {len(all_files)} files...")
        for file in all_files:
            src = os.path.join(workspace_en, file)
            dest = os.path.join(workspace_ar, file)
            parse_and_translate_file(src, dest, dry_run=False)
        print("\n[COMPLETE] All files translated successfully!")
        
    elif choice == '3':
        print("\nAvailable files:")
        for idx, file in enumerate(all_files, 1):
            print(f"{idx}. {file}")
            
        try:
            file_idx = int(input("\nEnter the file number to translate: ").strip()) - 1
            if 0 <= file_idx < len(all_files):
                selected_file = all_files[file_idx]
                src = os.path.join(workspace_en, selected_file)
                dest = os.path.join(workspace_ar, selected_file)
                parse_and_translate_file(src, dest, dry_run=False)
            else:
                print("[ERROR] Invalid choice!")
        except Exception as e:
            print(f"[ERROR] Invalid input: {e}")
            
    else:
        print("Exiting.")

if __name__ == "__main__":
    main()
