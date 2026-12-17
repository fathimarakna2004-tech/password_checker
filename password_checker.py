# ============================================================
# PROJECT 1: PASSWORD SECURITY CHECKER V2
# Made by: Fathima Rahna Aswar
# For: EY GDS Cybersecurity Internship
# What it does:
# 1. Check password strength (Score 0-100)
# 2. Generate strong password
# 3. Check if password is leaked in breach (HIBP API)
# ============================================================

import re
import hashlib
import getpass
import secrets
import string
import math
import urllib.request

# --- Our list of worst passwords - hackers try these FIRST ---
COMMON_PASSWORDS = [
    "123456", "password", "12345678", "qwerty", "123456789",
    "12345", "1234", "111111", "1234567", "dragon",
    "123123", "admin", "password1", "qwerty123", "fathima123",
    "letmein", "welcome", "monkey", "abc123", "football"
]

# ============================================================
# FUNCTION 1: Calculate Entropy - How random is password?
# ============================================================
def calculate_entropy(password):
    # How many types of characters are used?
    pool = 0
    if re.search(r"[a-z]", password):
        pool += 26
    if re.search(r"[A-Z]", password):
        pool += 26
    if re.search(r"[0-9]", password):
        pool += 10
    if re.search(r"[^a-zA-Z0-9]", password):
        pool += 32

    if pool == 0:
        return 0
    # Formula: length * log2(pool)
    entropy = len(password) * math.log2(pool)
    return round(entropy, 1)

# ============================================================
# FUNCTION 2: Estimate Crack Time
# ============================================================
def estimate_crack_time(entropy):
    # Hacker can try 10 billion guesses per second (fast computer)
    guesses_per_second = 10_000_000_000
    total_guesses = 2 ** entropy
    seconds = total_guesses / guesses_per_second

    if seconds < 1:
        return "Instant - Cracked in less than 1 second!"
    elif seconds < 60:
        return f"{int(seconds)} seconds"
    elif seconds < 3600:
        return f"{int(seconds / 60)} minutes"
    elif seconds < 86400:
        return f"{int(seconds / 3600)} hours"
    elif seconds < 31536000:
        return f"{int(seconds / 86400)} days"
    elif seconds < 315360000:
        return f"{int(seconds / 31536000)} years"
    else:
        return f"{int(seconds / 31536000)} years - Very Safe!"

# ============================================================
# FUNCTION 3: Check Breach - Have I Been Pwned API
# Uses k-anonymity: Only first 5 letters of hash sent, NOT full password
# ============================================================
def check_breach(password):
    print("\n--- Checking Breach (HIBP API) ---")
    print("Sending only first 5 letters of hash, NOT your password...")

    # Step 1: Make SHA-1 hash of password
    sha1_hash = hashlib.sha1(password.encode()).hexdigest().upper()
    prefix = sha1_hash[:5]  # First 5 letters - we send this only
    suffix = sha1_hash[5:]  # Rest - we keep this secret, check locally

    url = f"https://api.pwnedpasswords.com/range/{prefix}"

    try:
        # Step 2: Send Messenger Boy to website
        request = urllib.request.Request(url, headers={"User-Agent": "Password-Checker-V2"})
        response = urllib.request.urlopen(request, timeout=5)
        data = response.read().decode()

        # Step 3: Check if our suffix is in the list they sent back
        for line in data.splitlines():
            leaked_suffix, count = line.split(":")
            if leaked_suffix == suffix:
                print(f"🚨 DANGER! This password was found {count} times in data breaches!")
                print("Change this password NOW!")
                return int(count)

        print("✅ GOOD! This password was NOT found in any known breach.")
        return 0

    except Exception as e:
        print(f"⚠️ Could not check breach - No internet or API error: {e}")
        print("Skipping breach check, continuing with other checks...")
        return -1

# ============================================================
# FUNCTION 4: Check Password Strength - MAIN LOGIC
# This is what you asked: re.search for capital + number + small + symbol
# ============================================================
def check_password():
    print("\n=== CHECK MY PASSWORD ===")

    # getpass = typing is hidden, nobody can see over shoulder
    password = getpass.getpass("Enter your password (typing is hidden): ")

    if len(password) == 0:
        print("You didn't type anything!")
        return

    score = 0
    print("\n--- Checking... ---")

    # 1. LENGTH CHECK
    if len(password) >= 12:
        print(f"✅ Length: Good! {len(password)} letters")
        score += 30
    elif len(password) >= 8:
        print(f"🟡 Length: Okay, {len(password)} letters, but try to make 12")
        score += 15
    else:
        print(f"🔴 Length: Too short! Only {len(password)} letters. Make it 12")

    # 2. SMALL LETTER - re.search
    if re.search(r"[a-z]", password):
        print("✅ Has small letter (a-z)")
        score += 10
    else:
        print("🔴 No small letter. Add a-z")

    # 3. CAPITAL LETTER - re.search
    if re.search(r"[A-Z]", password):
        print("✅ Has CAPITAL letter (A-Z)")
        score += 15
    else:
        print("🔴 No CAPITAL letter. Add A-Z like F")

    # 4. NUMBER - re.search
    if re.search(r"[0-9]", password):
        print("✅ Has Number (0-9)")
        score += 15
    else:
        print("🔴 No Number. Add 0-9 like 7")

    # 5. SYMBOL - re.search
    if re.search(r"[^a-zA-Z0-9]", password):
        print("✅ Has Symbol (!@#$)")
        score += 15
    else:
        print("🔴 No Symbol. Add one like !")

    # 6. COMMON PASSWORD CHECK - Most important fix!
    if password.lower() in COMMON_PASSWORDS:
        print("🚨 DANGER! This is a COMMON password! Hackers try this FIRST!")
        print("Even if it's long, it's still WEAK!")
        score = 10  # Force very low score
    else:
        print("✅ Not a common password. Good!")
        score += 15

    # Make sure score is not more than 100
    if score > 100:
        score = 100

    # 7. ENTROPY
    entropy = calculate_entropy(password)
    print(f"\nEntropy: {entropy} bits (How random is it?)")

    # 8. CRACK TIME
    crack_time = estimate_crack_time(entropy)
    print(f"Estimated Crack Time: {crack_time}")

    # 9. BREACH CHECK
    check_breach(password)

    # FINAL RESULT
    print("\n------------------------------")
    print(f"YOUR SCORE: {score} / 100")

    if score >= 80:
        print("🏆 STRONG - Excellent! Keep this password.")
    elif score >= 50:
        print("🟡 MEDIUM - Can be better. Add missing items above.")
    else:
        print("🔴 WEAK - Change it now! Follow suggestions above.")
    print("------------------------------")

# ============================================================
# FUNCTION 5: Generate Strong Password - Using secrets (NOT random)
# ============================================================
def generate_password():
    print("\n=== GENERATE STRONG PASSWORD ===")
    try:
        length = int(input("How long? (e.g., 16): "))
    except:
        print("Please type a number!")
        return

    if length < 12:
        print("Too short! Making it 16 for safety.")
        length = 16

    # Must include all types to be strong
    all_chars = string.ascii_letters + string.digits + string.punctuation

    # secrets.choice = cannot be predicted by hacker (random can be predicted)
    password = "".join(secrets.choice(all_chars) for _ in range(length))

    print(f"\nYour New Strong Password: {password}")
    print(f"Length: {length} | Has small + CAPITAL + number + symbol")
    print("Copy it and save in a safe place. Don't share it!")

# ============================================================
# MAIN MENU - Program Starts Here
# ============================================================
def main():
    while True:
        print("\n=================================")
        print("  🔐 PASSWORD SECURITY CHECKER V2")
        print("  Made by Fathima Rahna Aswar")
        print("=================================")
        print("1. Check My Password")
        print("2. Generate Strong Password")
        print("3. Exit")

        choice = input("Choose 1, 2 or 3: ")

        if choice == "1":
            check_password()
        elif choice == "2":
            generate_password()
        elif choice == "3":
            print("\nBye! Stay safe, stay secure! 🔒")
            break
        else:
            print("Please type 1, 2 or 3 only!")

# Run the program
if __name__ == "__main__":
    main()



   

    







   
 

        





