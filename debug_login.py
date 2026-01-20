import json
import os

users_file = 'users.json'
print(f"Current working directory: {os.getcwd()}")
print(f"Looking for users file at: {os.path.abspath(users_file)}")

if not os.path.exists(users_file):
    print("ERROR: users.json not found in current directory.")
else:
    print("users.json found.")
    try:
        with open(users_file, 'r') as f:
            content = f.read()
            print(f"File content raw: {content}")
            f.seek(0)
            users = json.load(f)
            print(f"Loaded users: {users}")
            
            u = 'admin'
            p = 'admin123'
            
            if u in users:
                print(f"User '{u}' found.")
                stored_p = users[u]
                print(f"Stored password: '{stored_p}'")
                print(f"Input password: '{p}'")
                if stored_p == p:
                    print("SUCCESS: Password matches.")
                else:
                    print("FAILURE: Password does not match.")
                    print(f"Lengths: stored={len(stored_p)}, input={len(p)}")
            else:
                print(f"FAILURE: User '{u}' not found.")
                
    except Exception as e:
        print(f"ERROR: Exception while reading/parsing users.json: {e}")
