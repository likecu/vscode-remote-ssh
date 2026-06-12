import os
import shutil
import json
import glob

base_dir = "/Volumes/600g/app1/vs-plugin"
packages_dir = os.path.join(base_dir, "packages")

# 修复上一版脚本的引用问题
pkgs = {
    "core": {
        "name": "likecu-vscode-remote-ssh",
        "desc": "VS Code Remote-SSH 插件与核心管理工具",
        "dirs": ["vsix"],
        "match": None
    },
    "server-1.95-x64": {
        "name": "likecu-vscode-server-1.95-x64",
        "desc": "VS Code Server 1.95.x x64 离线包",
        "dirs": ["vscode-server"],
        "match": lambda f: "x64-1.95" in f
    },
    "server-1.95-arm64": {
        "name": "likecu-vscode-server-1.95-arm64",
        "desc": "VS Code Server 1.95.x arm64 离线包",
        "dirs": ["vscode-server"],
        "match": lambda f: "arm64-1.95" in f
    },
    "server-1.104-x64": {
        "name": "likecu-vscode-server-1.104-x64",
        "desc": "VS Code Server 1.104.x x64 离线包",
        "dirs": ["vscode-server"],
        "match": lambda f: "x64-1.104" in f
    },
    "server-1.104-arm64": {
        "name": "likecu-vscode-server-1.104-arm64",
        "desc": "VS Code Server 1.104.x arm64 离线包",
        "dirs": ["vscode-server"],
        "match": lambda f: "arm64-1.104" in f
    }
}

os.makedirs(packages_dir, exist_ok=True)

for pkg_id, pkg_info in pkgs.items():
    pkg_path = os.path.join(packages_dir, pkg_id)
    os.makedirs(pkg_path, exist_ok=True)
    
    # 写入 package.json
    pjson = {
      "name": pkg_info["name"],
      "version": "3.0.0",
      "description": pkg_info["desc"],
      "author": "likecu",
      "license": "MIT",
      "repository": {
        "type": "git",
        "url": "https://github.com/likecu/vscode-remote-ssh"
      },
      "files": list(pkg_info["dirs"]) # 必须使用 list 拷贝，避免引用污染
    }
    
    if pkg_id == "core":
        pjson["main"] = "index.js"
        pjson["bin"] = {"remote-ssh-vsix": "./index.js"}
        pjson["files"].extend(["index.js", "README.md"])
        
    with open(os.path.join(pkg_path, "package.json"), "w") as f:
        json.dump(pjson, f, indent=2)

    # 移动文件
    for d in pkg_info["dirs"]:
        src_dir = os.path.join(base_dir, d)
        dst_dir = os.path.join(pkg_path, d)
        os.makedirs(dst_dir, exist_ok=True)
        if os.path.exists(src_dir):
            for file in os.listdir(src_dir):
                if pkg_info["match"] is None or pkg_info["match"](file):
                    # 使用 copy 方便如果出错还能重来
                    shutil.copy(os.path.join(src_dir, file), os.path.join(dst_dir, file))

# 处理 Core 包的核心文件
shutil.copy(os.path.join(base_dir, "README.md"), os.path.join(packages_dir, "core", "README.md"))

# 读取原来的 index.js 并进行改造，使其支持跨包查找
with open(os.path.join(base_dir, "index.js"), "r") as f:
    js_content = f.read()

# 替换查找 Server 的逻辑，让它不仅找当前目录，还找 ../likecu-vscode-server-*
new_logic = """
function getAvailableServers() {
    let allServers = [];
    
    // 查找目录列表：当前目录，以及兄弟目录（跨npm包）
    const searchDirs = [
        path.join(__dirname, 'vscode-server'),
        ...require('fs').readdirSync(path.join(__dirname, '..'))
            .filter(d => d.startsWith('likecu-vscode-server-'))
            .map(d => path.join(__dirname, '..', d, 'vscode-server'))
    ];

    searchDirs.forEach(dir => {
        if (fs.existsSync(dir)) {
            const files = fs.readdirSync(dir)
                .filter(f => f.endsWith('.tar.gz'));
            
            files.forEach(f => {
                const match = f.match(/vscode-server-linux-(\\w+)-(.+)\\.tar\\.gz$/);
                allServers.push({
                    file: f,
                    version: match ? match[2] : f,
                    arch: match ? match[1] : 'unknown',
                    path: path.join(dir, f)
                });
            });
        }
    });
    
    // 去重并排序
    const unique = [];
    const seen = new Set();
    allServers.forEach(s => {
        if (!seen.has(s.file)) {
            seen.add(s.file);
            unique.push(s);
        }
    });
    
    return unique.sort((a, b) => b.version.localeCompare(a.version));
}
"""

js_content = js_content.replace(
    "function getAvailableServers() {",
    "// 替换的查找逻辑\n" + new_logic + "\nfunction OLD_getAvailableServers() {"
)

with open(os.path.join(packages_dir, "core", "index.js"), "w") as f:
    f.write(js_content)

print("✅ 包拆分与 CLI 重构完成！")
