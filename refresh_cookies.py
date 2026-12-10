"""
refresh_cookies.py
==================
Exports YouTube cookies from Chrome to cookies/youtube_cookies.txt
so yt-dlp can download videos without bot-detection errors.

Run: python refresh_cookies.py
(Chrome will be closed automatically.)
"""
import os, sys, shutil, sqlite3, tempfile, time, json, base64, ctypes, ctypes.wintypes, subprocess

# ── Check pycryptodome early ───────────────────────────────────────────────
try:
    from Crypto.Cipher import AES
except ImportError:
    print("[ERR] pycryptodome is not installed.")
    print("      Run: pip install pycryptodome")
    sys.exit(1)

OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cookies", "youtube_cookies.txt")
NETSCAPE_HEADER = "# Netscape HTTP Cookie File\n# https://curl.se/docs/http-cookies.html\n\n"

CHROME_BASE = r"C:\Users\Jatin\AppData\Local\Google\Chrome\User Data"
PROFILES = ["Default"] + [f"Profile {i}" for i in range(1, 11)]

# ── DPAPI decrypt ──────────────────────────────────────────────────────────

class DATA_BLOB(ctypes.Structure):
    _fields_ = [("cbData", ctypes.wintypes.DWORD),
                ("pbData", ctypes.POINTER(ctypes.c_char))]

def dpapi_decrypt(data: bytes) -> bytes:
    p = ctypes.create_string_buffer(data, len(data))
    blob_in  = DATA_BLOB(ctypes.sizeof(p), p)
    blob_out = DATA_BLOB()
    ok = ctypes.windll.crypt32.CryptUnprotectData(
        ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)
    )
    if not ok:
        raise RuntimeError("DPAPI decryption failed")
    result = ctypes.string_at(blob_out.pbData, blob_out.cbData)
    ctypes.windll.kernel32.LocalFree(blob_out.pbData)
    return result

def get_chrome_aes_key() -> bytes:
    path = os.path.join(CHROME_BASE, "Local State")
    with open(path, "r", encoding="utf-8") as f:
        ls = json.load(f)
    enc_key_b64 = ls["os_crypt"]["encrypted_key"]
    enc_key = base64.b64decode(enc_key_b64)[5:]   # strip b"DPAPI" prefix
    return dpapi_decrypt(enc_key)

# ── AES-GCM decrypt ────────────────────────────────────────────────────────

def decrypt_cookie_value(enc: bytes, aes_key: bytes) -> str:
    """Decrypt a Chrome AES-GCM encrypted cookie value. Raises on failure."""
    if enc[:3] in (b"v10", b"v20"):
        nonce      = enc[3:15]
        ciphertext = enc[15:-16]
        tag        = enc[-16:]
        cipher = AES.new(aes_key, AES.MODE_GCM, nonce=nonce)
        return cipher.decrypt_and_verify(ciphertext, tag).decode("utf-8", errors="replace")
    # Legacy unencrypted value (older Chrome / Linux)
    return enc.decode("utf-8", errors="replace")

# ── Cookie export ─────────────────────────────────────────────────────────

def export_from_db(db_path: str, aes_key: bytes, out_file, domain: str = "youtube") -> int:
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
        tmp_path = tmp.name
    shutil.copy2(db_path, tmp_path)
    count = 0
    decrypt_errors = 0
    try:
        conn = sqlite3.connect(tmp_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("""
            SELECT host_key, name, path, expires_utc, is_secure, encrypted_value, value
            FROM cookies WHERE host_key LIKE ?
        """, (f"%{domain}%",))
        now = int(time.time())
        rows = cur.fetchall()
        for row in rows:
            host    = row["host_key"]
            include = "TRUE" if host.startswith(".") else "FALSE"
            path    = row["path"] or "/"
            secure  = "TRUE" if row["is_secure"] else "FALSE"
            exp     = row["expires_utc"]
            expires = max(0, (exp - 11644473600000000) // 1000000) if exp else now + 86400 * 365
            name    = row["name"]
            enc_val = bytes(row["encrypted_value"]) if row["encrypted_value"] else b""

            if enc_val:
                try:
                    value = decrypt_cookie_value(enc_val, aes_key)
                except Exception as e:
                    decrypt_errors += 1
                    value = ""
            else:
                value = row["value"] or ""

            if name and value:
                out_file.write(f"{host}\t{include}\t{path}\t{secure}\t{expires}\t{name}\t{value}\n")
                count += 1

        conn.close()
        if decrypt_errors:
            print(f"     (WARN: {decrypt_errors}/{len(rows)} cookies could not be decrypted)")
    finally:
        os.unlink(tmp_path)
    return count

# ── Kill Chrome ────────────────────────────────────────────────────────────

def kill_chrome() -> bool:
    """Kill all chrome.exe processes. Returns True if any were killed."""
    result = subprocess.run(
        ["taskkill", "/F", "/IM", "chrome.exe", "/T"],
        capture_output=True, text=True
    )
    killed = "SUCCESS" in result.stdout
    if killed:
        print("[OK] Chrome processes terminated.")
    else:
        print("[--] Chrome was not running (or already closed).")
    return killed

# ── Main ──────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("  Chrome YouTube Cookie Exporter")
    print("=" * 60)
    print()
    print("[*] Closing Chrome automatically...")
    killed = kill_chrome()
    if killed:
        print("[*] Waiting 3 seconds for file handles to release...")
        time.sleep(3)
    print()

    print("[*] Reading Chrome encryption key...")
    try:
        aes_key = get_chrome_aes_key()
        print(f"[OK] Encryption key loaded ({len(aes_key)} bytes)")
    except Exception as e:
        print(f"[ERR] Could not read encryption key: {e}")
        sys.exit(1)

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    total = 0
    errors = []

    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(NETSCAPE_HEADER)
        for profile in PROFILES:
            for sub in ["Network\\Cookies", "Cookies"]:
                db = os.path.join(CHROME_BASE, profile, sub)
                if os.path.exists(db):
                    try:
                        n = export_from_db(db, aes_key, f)
                        if n > 0:
                            print(f"[OK] {profile}: {n} YouTube cookies exported")
                        else:
                            print(f"[--] {profile}: 0 YouTube cookies (not logged in or decryption issue)")
                        total += n
                    except PermissionError:
                        print(f"[!] {profile}: still locked, retrying after 3s...")
                        time.sleep(3)
                        try:
                            n = export_from_db(db, aes_key, f)
                            if n > 0:
                                print(f"[OK] {profile} (retry): {n} YouTube cookies exported")
                            total += n
                        except PermissionError:
                            msg = f"{profile}: still locked after retry"
                            print(f"[!] {msg}")
                            errors.append(msg)
                        except Exception as e:
                            print(f"[!] {profile} retry error: {e}")
                    except Exception as e:
                        print(f"[!] {profile}: {e}")
                    break  # found the Cookies file for this profile, move on

    print()
    print(f"Total cookies written: {total}")
    print(f"Output file: {OUTPUT}")

    if total == 0:
        print()
        print("[WARN] No cookies were exported.")
        if errors:
            print("  Still-locked profiles:", ", ".join(errors))
        print()
        print("  Manual fix:")
        print("  1. Open Task Manager (Ctrl+Shift+Esc) -> Details tab")
        print("  2. End ALL chrome.exe processes")
        print("  3. Run: python refresh_cookies.py")
        sys.exit(1)
    else:
        print()
        print("[DONE] Cookies ready! You can now run: streamlit run app.py")

if __name__ == "__main__":
    main()
