let currentPath = '';
let osType = 'Windows';

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    getSystemInfo();
    loadFileList();
    setupEventListeners();
});

// Get system info
function getSystemInfo() {
    fetch('/api/get-info')
        .then(r => r.json())
        .then(data => {
            currentPath = data.current_path;
            osType = data.os;
            document.getElementById('currentPath').value = currentPath;
            document.getElementById('osInfo').textContent = `${osType} • Python ${data.python_version}`;
            updateCommandPrefix();
        });
}

// Update command prefix based on OS
function updateCommandPrefix() {
    const prefix = osType === 'Windows' ? 'C:\\>' : '$ ';
    document.getElementById('commandPrefix').textContent = prefix;
}

// Setup event listeners
function setupEventListeners() {
    // Command execution
    document.getElementById('executeBtn').addEventListener('click', executeCommand);
    document.getElementById('commandInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') executeCommand();
    });

    // Quick commands
    document.querySelectorAll('.quick-cmd').forEach(btn => {
        btn.addEventListener('click', function() {
            document.getElementById('commandInput').value = this.dataset.cmd;
            executeCommand();
        });
    });

    // File operations
    document.getElementById('goHomeBtn').addEventListener('click', goHome);
    document.getElementById('refreshBtn').addEventListener('click', loadFileList);
    document.getElementById('clearOutputBtn').addEventListener('click', () => {
        document.getElementById('output').textContent = 'Ready for commands...';
    });

    // Modal operations
    document.getElementById('createFolderBtn').addEventListener('click', createFolder);
    document.getElementById('createFileBtn').addEventListener('click', createFile);
    
    // Enter key in modals
    document.getElementById('folderName').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') createFolder();
    });
    document.getElementById('fileName').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') createFile();
    });
}

// Execute command
function executeCommand() {
    const command = document.getElementById('commandInput').value.trim();
    if (!command) return;

    const output = document.getElementById('output');
    output.textContent = `Executing: ${command}\n\n`;

    fetch('/api/execute-command', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command: command })
    })
    .then(r => r.json())
    .then(data => {
        if (data.success) {
            output.textContent = data.output || '(No output)';
            output.classList.toggle('success', data.return_code === 0);
            output.classList.toggle('error', data.return_code !== 0);
        } else {
            output.textContent = `ERROR: ${data.error}`;
            output.classList.add('error');
        }
        loadFileList(); // Refresh file list
    })
    .catch(e => {
        output.textContent = `ERROR: ${e.message}`;
        output.classList.add('error');
    });
}

// Load file list
function loadFileList() {
    fetch('/api/list-directory', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ path: currentPath })
    })
    .then(r => r.json())
    .then(data => {
        if (data.success) {
            currentPath = data.current_path;
            document.getElementById('currentPath').value = currentPath;
            renderFileList(data.items);
        }
    });
}

// Render file list
function renderFileList(items) {
    const fileList = document.getElementById('fileList');
    fileList.innerHTML = '';

    if (items.length === 0) {
        fileList.innerHTML = '<div class="text-muted text-center py-4"><i class="fas fa-folder-open"></i><br>Folder is empty</div>';
        return;
    }

    items.forEach(item => {
        const li = document.createElement('div');
        li.className = 'list-group-item';
        
        const icon = item.type === 'folder' ? 'fas fa-folder' : 'fas fa-file';
        const sizeText = item.type === 'file' ? ` (${item.size_mb})` : '';
        
        li.innerHTML = `
            <div class="d-flex justify-content-between align-items-center">
                <div class="flex-grow-1" style="cursor: pointer;" onclick="handleItemClick('${item.path}', '${item.type}')">
                    <i class="${icon}"></i> <strong>${item.name}</strong><small class="text-muted">${sizeText}</small>
                </div>
                <div class="btn-group btn-group-sm">
                    <button class="btn btn-outline-danger btn-sm" onclick="deleteItem('${item.path}')">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
        `;
        fileList.appendChild(li);
    });
}

// Handle item click
function handleItemClick(path, type) {
    if (type === 'folder') {
        fetch('/api/change-directory', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ path: path })
        })
        .then(r => r.json())
        .then(data => {
            if (data.success) {
                currentPath = data.current_path;
                loadFileList();
            }
        });
    } else {
        // File preview/open (optional)
        alert(`File: ${path}`);
    }
}

// Create folder
function createFolder() {
    const folderName = document.getElementById('folderName').value.trim();
    if (!folderName) return;

    fetch('/api/create-folder', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
            folder_name: folderName,
            path: currentPath 
        })
    })
    .then(r => r.json())
    .then(data => {
        if (data.success) {
            alert(data.message);
            loadFileList();
            bootstrap.Modal.getInstance(document.getElementById('createFolderModal')).hide();
            document.getElementById('folderName').value = 'New Folder';
        } else {
            alert(`Error: ${data.error}`);
        }
    });
}

// Create file
function createFile() {
    const fileName = document.getElementById('fileName').value.trim();
    const fileContent = document.getElementById('fileContent').value;
    
    if (!fileName) {
        alert('Please enter a file name');
        return;
    }

    fetch('/api/create-file', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
            file_name: fileName,
            content: fileContent,
            path: currentPath 
        })
    })
    .then(r => r.json())
    .then(data => {
        if (data.success) {
            alert(data.message);
            loadFileList();
            bootstrap.Modal.getInstance(document.getElementById('createFileModal')).hide();
            document.getElementById('fileName').value = '';
            document.getElementById('fileContent').value = '';
        } else {
            alert(`Error: ${data.error}`);
        }
    });
}

// Delete item
function deleteItem(path) {
    if (!confirm(`Delete ${path}?`)) return;

    fetch('/api/delete', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ path: path })
    })
    .then(r => r.json())
    .then(data => {
        if (data.success) {
            alert(data.message);
            loadFileList();
        } else {
            alert(`Error: ${data.error}`);
        }
    });
}

// Go home
function goHome() {
    fetch('/api/get-info')
        .then(r => r.json())
        .then(data => {
            currentPath = data.home;
            document.getElementById('currentPath').value = currentPath;
            loadFileList();
        });
}
