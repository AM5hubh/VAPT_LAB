# Mock Active Directory: dict of username -> list of groups
active_directory = {}

# High-level groups for audit
high_level_groups = ['Domain Admins', 'Administrators', 'Enterprise Admins']

def add_user(username, groups):
    if username in active_directory:
        print(f"User {username} already exists.")
    else:
        active_directory[username] = groups
        print(f"User {username} added with groups: {groups}")

def remove_user(username):
    if username in active_directory:
        del active_directory[username]
        print(f"User {username} removed.")
    else:
        print(f"User {username} not found.")

def update_privileges(username, groups):
    if username in active_directory:
        active_directory[username] = groups
        print(f"User {username} privileges updated to: {groups}")
    else:
        print(f"User {username} not found.")

def display_all():
    if not active_directory:
        print("No users in Active Directory.")
    else:
        for user, groups in active_directory.items():
            print(f"{user}: {groups}")

def search_user(username):
    if username in active_directory:
        print(f"{username}: {active_directory[username]}")
    else:
        print(f"User {username} not found.")

def audit_privileges():
    flagged = []
    for user, groups in active_directory.items():
        high_count = sum(1 for g in groups if g in high_level_groups)
        if high_count > 1:  # Flag if more than 1 high-level group
            flagged.append((user, groups, high_count))
    if flagged:
        print("Flagged users with overly broad privileges:")
        for user, groups, count in flagged:
            print(f"  {user}: {groups} (High-level groups: {count})")
    else:
        print("No users flagged for overly broad privileges.")

# Demo
if __name__ == "__main__":
    # Add some users
    add_user('alice', ['Users', 'Domain Admins'])
    add_user('bob', ['Users', 'Administrators', 'Enterprise Admins'])
    add_user('charlie', ['Users'])

    # Display all
    print("\nAll users:")
    display_all()

    # Search
    print("\nSearch for alice:")
    search_user('alice')

    # Update
    update_privileges('charlie', ['Users', 'Domain Admins', 'Administrators'])

    # Audit
    print("\nAudit results:")
    audit_privileges()

    # Remove
    remove_user('bob')

    print("\nAfter removal:")
    display_all()