#!/bin/bash
# 查询 Remote-SSH 插件的所有版本号
# 使用 VS Code Marketplace REST API

curl -s -X POST \
  'https://marketplace.visualstudio.com/_apis/public/gallery/extensionquery' \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json;api-version=3.0-preview.1' \
  -d '{
    "filters": [
      {
        "criteria": [
          {
            "filterType": 7,
            "value": "ms-vscode-remote.remote-ssh"
          }
        ],
        "pageSize": 1,
        "sortBy": 0,
        "sortOrder": 0
      }
    ],
    "assetTypes": [],
    "flags": 914
  }' | python3 -c "
import sys, json
data = json.load(sys.stdin)
extensions = data.get('results', [{}])[0].get('extensions', [])
if extensions:
    versions = extensions[0].get('versions', [])
    for v in versions:
        version = v.get('version', '')
        target_platform = v.get('targetPlatform', 'universal')
        print(f'{version}\t{target_platform}')
"
