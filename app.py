from flask import Flask, render_template, request, jsonify, send_file
import os
import shutil
import subprocess
import platform
from pathlib import Path
import json

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

# Ensure uploads folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Current working directory for file operations
current_path = str(Path.home())
current_os = platform.system()  # Windows, Linux, Darwin

@app.route('/')
def index():
    return render_template('index.html', os_type=current_os)

@app.route('/api/list-directory', methods=['POST'])
def list_directory():
    global current_path
    data = request.get_json()
    path = data.get('path', current_path)
    
    try:
        # Validate path exists and is a directory
        if not os.path.isdir(path):
            return jsonify({'error': 'Invalid directory'}), 400
        
        current_path = path
        items = []
        
        for item in os.listdir(path):
            item_path = os.path.join(path, item)
            try:
                is_dir = os.path.isdir(item_path)
                size = os.path.getsize(item_path) if not is_dir else 0
                items.append({
                    'name': item,
                    'path': item_path,
                    'type': 'folder' if is_dir else 'file',
                    'size': size,
                    'size_mb': f"{size / (1024*1024):.2f} MB" if size > 0 else "0 B"
                })
            except:
                continue
        
        items.sort(key=lambda x: (x['type'] != 'folder', x['name']))
        
        return jsonify({
            'success': True,
            'items': items,
            'current_path': path
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/create-folder', methods=['POST'])
def create_folder():
    global current_path
    data = request.get_json()
    folder_name = data.get('folder_name', 'New Folder')
    path = data.get('path', current_path)
    
    try:
        new_folder_path = os.path.join(path, folder_name)
        
        # Prevent duplicate folders
        counter = 1
        original_path = new_folder_path
        while os.path.exists(new_folder_path):
            new_folder_path = os.path.join(path, f"{folder_name}_{counter}")
            counter += 1
        
        os.makedirs(new_folder_path)
        return jsonify({'success': True, 'message': f'Folder created: {os.path.basename(new_folder_path)}'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/create-file', methods=['POST'])
def create_file():
    global current_path
    data = request.get_json()
    file_name = data.get('file_name', 'new_file.txt')
    path = data.get('path', current_path)
    content = data.get('content', '')
    
    try:
        new_file_path = os.path.join(path, file_name)
        
        # Prevent duplicate files
        counter = 1
        original_path = new_file_path
        name, ext = os.path.splitext(file_name)
        while os.path.exists(new_file_path):
            new_file_path = os.path.join(path, f"{name}_{counter}{ext}")
            counter += 1
        
        with open(new_file_path, 'w') as f:
            f.write(content)
        
        return jsonify({'success': True, 'message': f'File created: {os.path.basename(new_file_path)}'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/delete', methods=['POST'])
def delete_item():
    data = request.get_json()
    path = data.get('path')
    
    try:
        if not path or not os.path.exists(path):
            return jsonify({'error': 'Path not found'}), 400
        
        if os.path.isdir(path):
            shutil.rmtree(path)
            msg = 'Folder deleted successfully'
        else:
            os.remove(path)
            msg = 'File deleted successfully'
        
        return jsonify({'success': True, 'message': msg})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/rename', methods=['POST'])
def rename_item():
    data = request.get_json()
    old_path = data.get('path')
    new_name = data.get('new_name')
    
    try:
        if not old_path or not os.path.exists(old_path):
            return jsonify({'error': 'Path not found'}), 400
        
        new_path = os.path.join(os.path.dirname(old_path), new_name)
        os.rename(old_path, new_path)
        
        return jsonify({'success': True, 'message': f'Renamed to: {new_name}'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def handle_linux_command(command):
    """Handle Linux commands natively with proper output"""
    global current_path
    cmd_lower = command.strip().lower()
    
    try:
        # ls - List directory
        if cmd_lower.startswith('ls'):
            args = command[2:].strip()
            list_path = current_path
            
            # Handle path argument
            if args and not args.startswith('-'):
                list_path = args
                if not os.path.isabs(list_path):
                    list_path = os.path.join(current_path, list_path)
            
            if not os.path.isdir(list_path):
                return f"ls: cannot access '{args}': No such file or directory", 1
            
            items = os.listdir(list_path)
            output = '\n'.join(sorted(items))
            return output, 0
        
        # pwd - Print working directory
        elif cmd_lower == 'pwd':
            return current_path, 0
        
        # mkdir - Make directory
        elif cmd_lower.startswith('mkdir '):
            dirname = command[6:].strip()
            new_path = dirname if os.path.isabs(dirname) else os.path.join(current_path, dirname)
            
            if os.path.exists(new_path):
                return f"mkdir: cannot create directory '{dirname}': File exists", 1
            
            os.makedirs(new_path)
            return f"Folder created: {dirname}", 0
        
        # touch - Create empty file
        elif cmd_lower.startswith('touch '):
            filename = command[6:].strip()
            new_path = filename if os.path.isabs(filename) else os.path.join(current_path, filename)
            
            if os.path.exists(new_path):
                # Update timestamp in real touch, but we'll just report it exists
                return f"File already exists: {filename}", 0
            
            # Create parent directories if needed
            os.makedirs(os.path.dirname(new_path), exist_ok=True)
            
            # Create empty file
            open(new_path, 'a').close()
            return f"File created: {filename}", 0
        
        # rm - Remove file/directory
        elif cmd_lower.startswith('rm '):
            target = command[3:].strip()
            # Handle -r and -rf flags
            if target.startswith('-r '):
                target = target[3:].strip()
            elif target.startswith('-rf '):
                target = target[4:].strip()
            
            full_path = target if os.path.isabs(target) else os.path.join(current_path, target)
            
            if not os.path.exists(full_path):
                return f"rm: cannot remove '{target}': No such file or directory", 1
            
            if os.path.isdir(full_path):
                shutil.rmtree(full_path)
                return f"Folder deleted: {target}", 0
            else:
                os.remove(full_path)
                return f"File deleted: {target}", 0
        
        # mv - Move/Rename file
        elif cmd_lower.startswith('mv '):
            args = command[3:].strip().split()
            if len(args) < 2:
                return "mv: missing operand", 1
            
            source = args[0]
            dest = ' '.join(args[1:])
            
            source_path = source if os.path.isabs(source) else os.path.join(current_path, source)
            dest_path = dest if os.path.isabs(dest) else os.path.join(current_path, dest)
            
            if not os.path.exists(source_path):
                return f"mv: cannot access '{source}': No such file or directory", 1
            
            os.rename(source_path, dest_path)
            return f"Renamed: {source} -> {dest}", 0
        
        # cat - Display file contents
        elif cmd_lower.startswith('cat '):
            filename = command[4:].strip()
            file_path = filename if os.path.isabs(filename) else os.path.join(current_path, filename)
            
            if not os.path.exists(file_path):
                return f"cat: {filename}: No such file or directory", 1
            
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read(), 0
        
        # cd - Change directory
        elif cmd_lower.startswith('cd '):
            new_dir = command[3:].strip()
            new_path = new_dir if os.path.isabs(new_dir) else os.path.join(current_path, new_dir)
            
            if not os.path.isdir(new_path):
                return f"cd: {new_dir}: No such file or directory", 1
            
            current_path = new_path
            return f"Changed to: {current_path}", 0
        
        # cp - Copy file
        elif cmd_lower.startswith('cp '):
            args = command[3:].strip().split()
            if len(args) < 2:
                return "cp: missing operand", 1
            
            source = args[0]
            dest = ' '.join(args[1:])
            
            source_path = source if os.path.isabs(source) else os.path.join(current_path, source)
            dest_path = dest if os.path.isabs(dest) else os.path.join(current_path, dest)
            
            if not os.path.exists(source_path):
                return f"cp: cannot access '{source}': No such file or directory", 1
            
            shutil.copy2(source_path, dest_path)
            return f"Copied: {source} -> {dest}", 0
        
        else:
            # Not a Linux command, return None to use shell
            return None, None
    
    except Exception as e:
        return f"Error: {str(e)}", 1

@app.route('/api/execute-command', methods=['POST'])
def execute_command():
    """Execute shell commands or handle Linux commands natively"""
    global current_path
    data = request.get_json()
    command = data.get('command', '')
    
    if not command:
        return jsonify({'error': 'No command provided'}), 400
    
    try:
        # Try to handle as Linux command first
        output, return_code = handle_linux_command(command)
        
        if output is not None:
            # Command was handled
            return jsonify({
                'success': return_code == 0,
                'output': output,
                'return_code': return_code,
                'command': command
            })
        
        # If not a Linux command, execute as shell command
        if current_os == 'Windows':
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
                cwd=current_path
            )
        else:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
                cwd=current_path
            )
        
        output = result.stdout
        if result.stderr:
            output += "\n[ERROR]\n" + result.stderr
        
        return jsonify({
            'success': result.returncode == 0,
            'output': output if output else f"[Command executed with return code {result.returncode}]",
            'return_code': result.returncode,
            'command': command
        })
    except subprocess.TimeoutExpired:
        return jsonify({'error': 'Command timed out (30 seconds limit)', 'command': command}), 500
    except Exception as e:
        return jsonify({'error': str(e), 'command': command}), 500

@app.route('/api/execute-commands-batch', methods=['POST'])
def execute_commands_batch():
    """Execute multiple commands in sequence"""
    data = request.get_json()
    commands = data.get('commands', [])
    
    if not commands:
        return jsonify({'error': 'No commands provided'}), 400
    
    results = []
    try:
        for cmd in commands:
            try:
                result = subprocess.run(
                    cmd,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=30,
                    cwd=current_path
                )
                
                output = result.stdout
                if result.stderr:
                    output += "\n[ERROR]\n" + result.stderr
                
                results.append({
                    'command': cmd,
                    'output': output,
                    'success': result.returncode == 0,
                    'return_code': result.returncode
                })
            except subprocess.TimeoutExpired:
                results.append({
                    'command': cmd,
                    'output': 'Command timed out',
                    'success': False,
                    'return_code': -1
                })
        
        return jsonify({'success': True, 'results': results})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/change-directory', methods=['POST'])
def change_directory():
    """Change the working directory"""
    global current_path
    data = request.get_json()
    new_path = data.get('path', current_path)
    
    try:
        if not os.path.isdir(new_path):
            return jsonify({'error': 'Directory not found'}), 400
        
        current_path = new_path
        return jsonify({
            'success': True,
            'current_path': current_path,
            'message': f'Changed to: {current_path}'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/get-info', methods=['GET'])
def get_info():
    """Get system and app info"""
    return jsonify({
        'os': current_os,
        'current_path': current_path,
        'home': str(Path.home()),
        'python_version': platform.python_version()
    })

if __name__ == '__main__':
    print(f"\n{'='*50}")
    print(f"Command Executor & File Manager - {current_os}")
    print(f"{'='*50}")
    print(f"Open your browser to: http://localhost:5000")
    print(f"Home directory: {current_path}")
    print(f"{'='*50}\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
