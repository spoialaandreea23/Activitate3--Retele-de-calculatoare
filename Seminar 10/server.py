
import socket
import json
import os
import threading


import socket
import json
import os
from pathlib import Path


import socket
import json
import os
import threading


SERVER_HOST = 'localhost'
SERVER_PORT = 5000
FILES_DIR = 'files'
DEFAULT_USER = 'student'
DEFAULT_PASSWORD = '1234'

def ensure_files_dir():
    """Ensure files directory exists"""
    if not os.path.exists(FILES_DIR):
        os.makedirs(FILES_DIR)
        print(f"✓ Directory '{FILES_DIR}' created")

def authenticate(username, password):
    """Authenticate user"""
    return username == DEFAULT_USER and password == DEFAULT_PASSWORD

def handle_client(conn, addr):
    """Handle client connection"""
    print(f"\n🔗 Client connected from {addr}")
    authenticated = False
    current_user = None
    
    try:
        while True:
            request_data = conn.recv(4096).decode('utf-8')
            if not request_data:
                break
            
            try:
                request = json.loads(request_data)
                command = request.get('command')
                print(f"📨 Command received: {command}")
                
                
                if command == 'login':
                    username = request.get('username')
                    password = request.get('password')
                    if authenticate(username, password):
                        authenticated = True
                        current_user = username
                        response = {'status': 'success', 'message': f'Welcome {username}!'}
                        print(f"✓ User {username} authenticated")
                    else:
                        response = {'status': 'error', 'message': 'Invalid credentials'}
                
                elif not authenticated:
                    response = {'status': 'error', 'message': 'Not authenticated. Use login first'}
                
                
                elif command == 'create_file':
                    filename = request.get('filename')
                    content = request.get('content', '')
                    filepath = os.path.join(FILES_DIR, filename)
                    with open(filepath, 'w') as f:
                        f.write(content)
                    response = {'status': 'success', 'message': f'File {filename} created'}

                elif command == 'upload':
                    filename = request.get('filename')
                    content = request.get('content')
                    filepath = os.path.join(FILES_DIR, filename)
                    with open(filepath, 'w') as f:
                        f.write(content)
                    response = {'status': 'success', 'message': f'File {filename} uploaded'}

                elif command == 'rename_file':
                    old_name = request.get('old_name')
                    new_name = request.get('new_name')
                    old_path = os.path.join(FILES_DIR, old_name)
                    new_path = os.path.join(FILES_DIR, new_name)
                    if os.path.exists(old_path):
                        os.rename(old_path, new_path)
                        response = {'status': 'success', 'message': f'Renamed {old_name} to {new_name}'}
                    else:
                        response = {'status': 'error', 'message': 'Source file not found'}

                elif command == 'read_file':
                    filename = request.get('filename')
                    filepath = os.path.join(FILES_DIR, filename)
                    if os.path.exists(filepath):
                        with open(filepath, 'r') as f:
                            content = f.read()
                        response = {'status': 'success', 'content': content, 'message': 'File read successfully'}
                    else:
                        response = {'status': 'error', 'message': 'File not found'}

                elif command == 'download':
                    filename = request.get('filename')
                    filepath = os.path.join(FILES_DIR, filename)
                    if os.path.exists(filepath):
                        with open(filepath, 'r') as f:
                            content = f.read()
                        response = {'status': 'success', 'content': content, 'message': 'File data sent'}
                    else:
                        response = {'status': 'error', 'message': 'File not found on server'}

                elif command == 'edit_file':
                    filename = request.get('filename')
                    content = request.get('content')
                    filepath = os.path.join(FILES_DIR, filename)
                    if os.path.exists(filepath):
                        with open(filepath, 'w') as f:
                            f.write(content)
                        response = {'status': 'success', 'message': f'File {filename} updated'}
                    else:
                        response = {'status': 'error', 'message': 'File not found'}

                elif command == 'see_file_operation_history':
                    filename = request.get('filename')
                    
                    response = {'status': 'success', 'message': f'History for {filename}: Created/Modified via FTP'}

                elif command == 'list_files':
                    files = os.listdir(FILES_DIR)
                    response = {'status': 'success', 'files': files}

                elif command == 'logout':
                    authenticated = False
                    response = {'status': 'success', 'message': 'Logged out'}
                
                else:
                    response = {'status': 'error', 'message': f'Unknown command: {command}'}
                
            except Exception as e:
                response = {'status': 'error', 'message': str(e)}
            
            conn.send(json.dumps(response).encode('utf-8'))
    except:
        pass
    finally:
        conn.close()

def start_server():
    ensure_files_dir()
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((SERVER_HOST, SERVER_PORT))
    server_socket.listen(5)
    print(f"🚀 FTP SERVER STARTED on {SERVER_HOST}:{SERVER_PORT}")
    try:
        while True:
            conn, addr = server_socket.accept()
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        server_socket.close()

if _name_ == '_main_':
    start_server()
