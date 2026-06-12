#!/usr/bin/env node

/**
 * Remote-SSH VSIX + VS Code Server 离线包管理工具
 * 
 * 功能：
 *   - 列出可用的 Remote-SSH 插件版本
 *   - 安装指定版本到 VS Code
 *   - 列出可用的 VS Code Server 离线包
 *   - 输出 Server 包路径供传输使用
 * 
 * 用法:
 *   remote-ssh-vsix list              - 列出所有可用插件版本
 *   remote-ssh-vsix install [ver]     - 安装指定版本到 VS Code
 *   remote-ssh-vsix path [ver]        - 输出指定版本的 VSIX 文件路径
 *   remote-ssh-vsix server            - 列出可用的 VS Code Server 包
 *   remote-ssh-vsix server-path [ver] [arch] - 输出 Server 包路径
 * 
 * @returns {void}
 */

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

const VSIX_DIR = path.join(__dirname, 'vsix');
const SERVER_DIR = path.join(__dirname, 'vscode-server');

/**
 * 获取所有可用的 VSIX 文件信息
 * 
 * @returns {Array<{file: string, version: string, path: string}>} VSIX 文件列表
 */
function getAvailableVersions() {
    if (!fs.existsSync(VSIX_DIR)) return [];
    const files = fs.readdirSync(VSIX_DIR)
        .filter(f => f.endsWith('.vsix'))
        .sort()
        .reverse();
    
    return files.map(f => {
        const match = f.match(/remote-ssh-(.+)\.vsix$/);
        return {
            file: f,
            version: match ? match[1] : f,
            path: path.join(VSIX_DIR, f)
        };
    });
}

/**
 * 获取所有可用的 VS Code Server 包信息
 * 
 * @returns {Array<{file: string, version: string, arch: string, path: string}>}
 */
function getAvailableServers() {
    if (!fs.existsSync(SERVER_DIR)) return [];
    const files = fs.readdirSync(SERVER_DIR)
        .filter(f => f.endsWith('.tar.gz'))
        .sort()
        .reverse();
    
    return files.map(f => {
        const match = f.match(/vscode-server-linux-(\w+)-(.+)\.tar\.gz$/);
        return {
            file: f,
            version: match ? match[2] : f,
            arch: match ? match[1] : 'unknown',
            path: path.join(SERVER_DIR, f)
        };
    });
}

/**
 * 列出所有可用插件版本
 * @returns {void}
 */
function listVersions() {
    const versions = getAvailableVersions();
    console.log('\n📦 Remote-SSH 可用离线版本:\n');
    console.log('  版本号                    文件大小');
    console.log('  ' + '-'.repeat(50));
    
    versions.forEach(v => {
        const stats = fs.statSync(v.path);
        const size = (stats.size / 1024 / 1024).toFixed(1) + ' MB';
        console.log(`  ${v.version.padEnd(28)} ${size}`);
    });
    
    console.log(`\n  共 ${versions.length} 个版本\n`);
    console.log('  安装命令: remote-ssh-vsix install <版本号>');
    console.log('  例如:     remote-ssh-vsix install 0.122\n');
}

/**
 * 列出所有可用 VS Code Server 包
 * @returns {void}
 */
function listServers() {
    const servers = getAvailableServers();
    console.log('\n🖥️  VS Code Server 可用离线包:\n');
    console.log('  版本号        架构      文件大小');
    console.log('  ' + '-'.repeat(50));
    
    servers.forEach(s => {
        const stats = fs.statSync(s.path);
        const size = (stats.size / 1024 / 1024).toFixed(1) + ' MB';
        console.log(`  ${s.version.padEnd(14)} ${s.arch.padEnd(10)} ${size}`);
    });
    
    console.log(`\n  共 ${servers.length} 个包\n`);
    console.log('  部署命令:');
    console.log('  1. scp <包路径> user@remote:~/');
    console.log('  2. 在远程机器执行:');
    console.log('     COMMIT=$(tar -tf <包名> | head -1 | cut -d/ -f1 | sed "s/vscode-server-linux-.*-//")');
    console.log('     mkdir -p ~/.vscode-server/cli/servers/Stable-$COMMIT/server');
    console.log('     tar -xzf <包名> -C ~/.vscode-server/cli/servers/Stable-$COMMIT/server --strip-components=1\n');
}

/**
 * 安装指定版本到 VS Code
 * 
 * @param {string} targetVersion - 目标版本号（部分匹配即可）
 * @returns {void}
 * @throws {Error} 未找到匹配版本时抛出
 */
function installVersion(targetVersion) {
    const versions = getAvailableVersions();
    const match = versions.find(v => v.version.includes(targetVersion));
    
    if (!match) {
        console.error(`❌ 未找到匹配版本: ${targetVersion}`);
        console.log('可用版本:');
        versions.forEach(v => console.log(`  - ${v.version}`));
        process.exit(1);
    }
    
    console.log(`\n🔧 正在安装 Remote-SSH ${match.version} ...\n`);
    
    try {
        execSync(`code --install-extension "${match.path}" --force`, { stdio: 'inherit' });
        console.log(`\n✅ 安装成功: ${match.version}\n`);
    } catch (err) {
        console.error('\n❌ 安装失败，请确保 VS Code 的 code 命令在 PATH 中');
        console.log('手动安装: VS Code → Ctrl+Shift+P → "Extensions: Install from VSIX..."');
        console.log(`文件路径: ${match.path}\n`);
        process.exit(1);
    }
}

/**
 * 输出指定版本的 VSIX 文件绝对路径
 * 
 * @param {string} targetVersion - 目标版本号（部分匹配即可）
 * @returns {void}
 */
function getPath(targetVersion) {
    const versions = getAvailableVersions();
    const match = versions.find(v => v.version.includes(targetVersion));
    
    if (!match) {
        console.error(`❌ 未找到匹配版本: ${targetVersion}`);
        process.exit(1);
    }
    
    console.log(match.path);
}

/**
 * 输出指定 VS Code Server 包路径
 * 
 * @param {string} targetVersion - 目标版本号
 * @param {string} arch - 架构 (x64 或 arm64)
 * @returns {void}
 */
function getServerPath(targetVersion, arch) {
    const servers = getAvailableServers();
    const match = servers.find(s => 
        s.version.includes(targetVersion) && 
        (!arch || s.arch.includes(arch))
    );
    
    if (!match) {
        console.error(`❌ 未找到匹配: ${targetVersion} ${arch || ''}`);
        process.exit(1);
    }
    
    console.log(match.path);
}

// 主逻辑
const args = process.argv.slice(2);
const command = args[0] || 'list';

switch (command) {
    case 'list':
    case 'ls':
        listVersions();
        break;
    case 'install':
    case 'i':
        if (!args[1]) {
            console.error('❌ 请指定版本号，如: remote-ssh-vsix install 0.122');
            process.exit(1);
        }
        installVersion(args[1]);
        break;
    case 'path':
    case 'p':
        if (!args[1]) {
            console.error('❌ 请指定版本号');
            process.exit(1);
        }
        getPath(args[1]);
        break;
    case 'server':
    case 's':
        listServers();
        break;
    case 'server-path':
    case 'sp':
        if (!args[1]) {
            console.error('❌ 请指定版本号，如: remote-ssh-vsix server-path 1.95.3 x64');
            process.exit(1);
        }
        getServerPath(args[1], args[2]);
        break;
    default:
        console.log('用法:');
        console.log('  remote-ssh-vsix list              列出可用插件版本');
        console.log('  remote-ssh-vsix install <版本>    安装插件到 VS Code');
        console.log('  remote-ssh-vsix path <版本>       输出 VSIX 路径');
        console.log('  remote-ssh-vsix server            列出 VS Code Server 包');
        console.log('  remote-ssh-vsix server-path <版本> [架构]  输出 Server 包路径');
        break;
}
