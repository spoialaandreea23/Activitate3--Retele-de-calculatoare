import socket
import json
import os
from pathlib import Path


SERVER_HOST = 'localhost'
SERVER_PORT = 5000
LOCAL_FILES_DIR = 'local_files'

class FTPClient:
    def _init_(self):
        self.socket = None
        self.authenticated = False
        self.current_user = None
        self.ensure_local_dir()
    
    def ensure_local_dir(self):
        if not os.path.exists(LOCAL_FILES_DIR):
            os.makedirs(LOCAL_FILES_DIR)
    
    def connect(self):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((SERVER_HOST, SERVER_PORT))
            print(f"✓ Connected to {SERVER_HOST}:{SERVER_PORT}")
            return True
        except Exception as e:
            print(f"✗ Connection failed: {str(e)}")
            return False
    
    def send_command(self, command_data):
        try:
            self.socket.send(json.dumps(command_data).encode('utf-8'))
            response = self.socket.recv(4096).decode('utf-8')
            return json.loads(response)
        except Exception as e:
            return {'status': 'error', 'message': str(e)}

    def login(self, username, password):
        command = {'command': 'login', 'username': username, 'password': password}
        response = self.send_command(command)
        if response['status'] == 'success':
            self.authenticated = True
            self.current_user = username
            print(f"✓ {response['message']}")
        else:
            print(f"✗ {response['message']}")
        return self.authenticated

    def create_file(self):
        filename = input("Enter filename (e.g. test.txt): ").strip()
        content = input("Enter content: ").strip()
        filepath = os.path.join(LOCAL_FILES_DIR, filename)
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"✓ Local file '{filename}' created.")

    def upload(self):
        files = os.listdir(LOCAL_FILES_DIR)
        if not files: return print("No local files.")
        for i, f in enumerate(files, 1): print(f"{i}. {f}")
        idx = int(input("Select file number: ")) - 1
        filename = files[idx]
        with open(os.path.join(LOCAL_FILES_DIR, filename), 'r') as f:
            content = f.read()
        response = self.send_command({'command': 'upload', 'filename': filename, 'content': content})
        print(f"{'✓' if response['status'] == 'success' else '✗'} {response['message']}")

    # --- STUDENT IMPLEMENTATIONS ---

    def rename_file(self):
        print("\n✏️ RENAME FILE")
        old_name = input("Current filename on server: ").strip()
        new_name = input("New filename: ").strip()
        response = self.send_command({'command': 'rename_file', 'old_name': old_name, 'new_name': new_name})
        print(f"{'✓' if response['status'] == 'success' else '✗'} {response['message']}")

    def read_file(self):
        print("\n📖 READ FILE")
        filename = input("Filename to read from server: ").strip()
        response = self.send_command({'command': 'read_file', 'filename': filename})
        if response['status'] == 'success':
            print(f"\n--- CONTENT ---\n{response['content']}\n---------------")
        else:
            print(f"✗ {response['message']}")

    def download(self):
        print("\n📥 DOWNLOAD FILE")
        filename = input("Filename to download: ").strip()
        response = self.send_command({'command': 'download', 'filename': filename})
        if response['status'] == 'success':
            filepath = os.path.join(LOCAL_FILES_DIR, filename)
            with open(filepath, 'w') as f:
                f.write(response['content'])
            print(f"✓ Saved to {filepath}")
        else:
            print(f"✗ {response['message']}")

    def edit_file(self):
        print("\n🛠️ EDIT FILE")
        filename = input("Filename to edit: ").strip()
        new_content = input("Enter new content: ").strip()
        response = self.send_command({'command': 'edit_file', 'filename': filename, 'content': new_content})
        print(f"{'✓' if response['status'] == 'success' else '✗'} {response['message']}")

    def see_file_operation_history(self):
        print("\n📜 FILE HISTORY")
        filename = input("Check history for: ").strip()
        response = self.send_command({'command': 'see_file_operation_history', 'filename': filename})
        print(f"ℹ️ {response['message']}")

    def list_files(self):
        response = self.send_command({'command': 'list_files'})
        if response['status'] == 'success':
            print("\n📂 Server Files:", ", ".join(response.get('files', [])))
        else:
            print(f"✗ {response['message']}")

    def logout(self):
        response = self.send_command({'command': 'logout'})
        self.authenticated = False
        print(f"✓ {response['message']}")

    def run(self):
        if not self.connect(): return
        while True:
            print(f"\nUser: {self.current_user if self.authenticated else 'None'}")
            print("1.Login 2.CreateLocally 3.Upload 4.Rename 5.Read 6.Download 7.Edit 8.History 9.List 10.Logout 0.Exit")
            choice = input("Choice: ").strip()
            if choice == '1': self.login(input("User: "), input("Pass: "))
            elif choice == '2': self.create_file()
            elif choice in ['3','4','5','6','7','8','9','10'] and not self.authenticated: print("Login first!")
            elif choice == '3': self.upload()
            elif choice == '4': self.rename_file()
            elif choice == '5': self.read_file()
            elif choice == '6': self.download()
            elif choice == '7': self.edit_file()
            elif choice == '8': self.see_file_operation_history()
            elif choice == '9': self.list_files()
            elif choice == '10': self.logout()
            elif choice == '0': break
        if self.socket: self.socket.close()

if _name_ == '_main_':
    FTPClient().run()