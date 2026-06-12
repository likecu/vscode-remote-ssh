import os
import shutil
import json

base_dir = "/Volumes/600g/app1/vs-plugin"
packages_dir = os.path.join(base_dir, "packages")

# 定义包结构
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
      "version": "2.0.0",
      "description": pkg_info["desc"],
      "author": "likecu",
      "license": "MIT",
      "repository": {
        "type": "git",
        "url": "https://github.com/likecu/vscode-remote-ssh"
      },
      "files": pkg_info["dirs"]
    }
    
    # Core 包特殊处理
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
                    shutil.move(os.path.join(src_dir, file), os.path.join(dst_dir, file))

# 复制 README 和 index.js 到 core
shutil.copy(os.path.join(base_dir, "README.md"), os.path.join(packages_dir, "core", "README.md"))
shutil.copy(os.path.join(base_dir, "index.js"), os.path.join(packages_dir, "core", "index.js"))

print("✅ 包拆分完成")
