import re
import hashlib
import csv

# Common weak passwords (small list for demo)
common_passwords = ['password', '123456', 'qwerty', 'admin', 'letmein']

def check_password_strength(password):
    score = 0
    feedback = []

    # Length check
    if len(password) < 8:
        feedback.append("Password too short (min 8 characters)")
    elif len(password) > 128:
        feedback.append("Password too long (max 128 characters)")
    else:
        score += 1

    # Uppercase
    if re.search(r'[A-Z]', password):
        score += 1
    else:
        feedback.append("Missing uppercase letter")

    # Lowercase
    if re.search(r'[a-z]', password):
        score += 1
    else:
        feedback.append("Missing lowercase letter")

    # Numbers
    if re.search(r'\d', password):
        score += 1
    else:
        feedback.append("Missing number")

    # Special characters
    if re.search(r'[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\/?]', password):
        score += 1
    else:
        feedback.append("Missing special character")

    # Not common
    if password.lower() in common_passwords:
        feedback.append("Password is a common word")
    else:
        score += 1

    # Strength rating
    if score < 3:
        strength = "Weak"
    elif score < 5:
        strength = "Moderate"
    else:
        strength = "Strong"

    return strength, feedback, score

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Main
if __name__ == "__main__":
    # Single password check
    test_password = "MySecurePass123!"
    strength, feedback, score = check_password_strength(test_password)
    hashed = hash_password(test_password)
    print(f"Password: {test_password}")
    print(f"Strength: {strength} (Score: {score})")
    print(f"Feedback: {feedback}")
    print(f"Hash: {hashed}")
    print()

    # Bulk check from file
    input_file = '../data/passwords.txt'
    output_file = '../data/password_results.csv'

    try:
        with open(input_file, 'r') as f:
            passwords = [line.strip() for line in f if line.strip()]

        results = []
        for pwd in passwords:
            strength, feedback, score = check_password_strength(pwd)
            hashed = hash_password(pwd)
            results.append({
                'password': pwd,
                'strength': strength,
                'score': score,
                'feedback': '; '.join(feedback),
                'hash': hashed
            })

        # Write to CSV
        with open(output_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['password', 'strength', 'score', 'feedback', 'hash'])
            writer.writeheader()
            writer.writerows(results)

        print(f"Bulk check completed. Results saved to {output_file}")

    except FileNotFoundError:
        print(f"Input file {input_file} not found. Create it with one password per line.")