import smtplib
import dns.resolver
import socket

# List of email addresses to verify
emails = ['test@example.com', 'ironthorhulk030504@gmail.com', 'user@gmail.com']  # Replace with actual emails

# Function to verify email using SMTP
def verify_email(email):
    try:
        domain = email.split('@')[1]
        # Get MX records
        mx_records = dns.resolver.resolve(domain, 'MX')
        mx_record = str(mx_records[0].exchange)
        
        # Connect to SMTP server
        server = smtplib.SMTP(mx_record, 25, timeout=10)
        server.set_debuglevel(0)  # Set to 1 for debug output
        
        # HELO
        server.helo(socket.gethostname())
        
        # MAIL FROM (dummy)
        server.mail('test@verification.com')
        
        # RCPT TO
        code, message = server.rcpt(email)
        
        server.quit()
        
        if code == 250:
            return 'valid', f'Code {code}: {message.decode()}'
        elif code == 550:
            return 'invalid', f'Code {code}: {message.decode()}'
        else:
            return 'filtered', f'Code {code}: {message.decode()}'
    except Exception as e:
        return 'error', str(e)

# Dictionary to store results
results = {}

for email in emails:
    status, response = verify_email(email)
    results[email] = {'status': status, 'response': response}
    print(f'{email}: {status} - {response}')

# Summary
valid_count = sum(1 for r in results.values() if r['status'] == 'valid')
invalid_count = sum(1 for r in results.values() if r['status'] == 'invalid')
filtered_count = sum(1 for r in results.values() if r['status'] == 'filtered')
error_count = sum(1 for r in results.values() if r['status'] == 'error')

print('\nSummary Report:')
print(f'Valid emails: {valid_count}')
print(f'Invalid emails: {invalid_count}')
print(f'Filtered emails: {filtered_count}')
print(f'Errors: {error_count}')