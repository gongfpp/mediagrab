#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""安装回归：全新浏览器配置也必须写入 Native Messaging 注册文件。"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent


def prepare_repo(tmp):
    """在临时目录里复制安装所需文件，绝不改动当前工作区的 manifest/密钥。"""
    repo = tmp / 'repo'
    repo.mkdir()
    shutil.copy2(ROOT / 'install.sh', repo / 'install.sh')
    shutil.copytree(ROOT / 'native', repo / 'native')
    (repo / 'extension').mkdir()
    shutil.copy2(ROOT / 'extension' / 'manifest.json', repo / 'extension' / 'manifest.json')
    (repo / 'build').mkdir()
    shutil.copy2(ROOT / 'build' / 'nm_client.py', repo / 'build' / 'nm_client.py')
    return repo


def run_install(repo, home):
    env = dict(os.environ)
    env['HOME'] = str(home)
    # 不依赖本机代理环境；协议自检只需本机 stdin/stdout 通信。
    for key in list(env):
        if key.lower().endswith('_proxy'):
            env.pop(key, None)
    result = subprocess.run(
        ['/bin/bash', str(repo / 'install.sh')],
        cwd=repo, env=env, capture_output=True, timeout=60,
    )
    # 安装器混合了中文与终端样式字节；断言只看文本，解码失败不应中断测试。
    result.stdout = result.stdout.decode('utf-8', errors='replace')
    result.stderr = result.stderr.decode('utf-8', errors='replace')
    return result


def pass_(message):
    print('PASS ' + message)


def main():
    with tempfile.TemporaryDirectory(prefix='mediagrab-install-test-') as raw:
        tmp = Path(raw)

        # 实际情况：Chrome 已经启动并建立主配置目录，但从未安装过 native
        # messaging host，所以 NativeMessagingHosts 子目录还不存在。
        home = tmp / 'home-with-chrome'
        chrome = home / 'Library' / 'Application Support' / 'Google' / 'Chrome'
        chrome.mkdir(parents=True)
        reg_dir = chrome / 'NativeMessagingHosts'
        assert not reg_dir.exists()

        repo = prepare_repo(tmp)
        result = run_install(repo, home)
        combined = result.stdout + result.stderr
        assert result.returncode == 0, combined
        pass_('全新 Chrome 配置安装退出 0')

        reg = reg_dir / 'com.mass.mediagrab.json'
        assert reg.is_file(), combined
        pass_('安装器创建 NativeMessagingHosts 并写入注册文件')

        manifest = json.loads(reg.read_text(encoding='utf-8'))
        ext_id = (repo / 'build' / 'extension_id.txt').read_text(encoding='utf-8').strip()
        assert manifest['name'] == 'com.mass.mediagrab'
        assert manifest['type'] == 'stdio'
        assert manifest['allowed_origins'] == ['chrome-extension://%s/' % ext_id]
        pass_('注册内容使用本次生成的扩展 ID')

        host = home / 'Library' / 'Application Support' / 'MediaGrab' / 'host' / 'mediagrab-host'
        assert manifest['path'] == str(host)
        assert host.is_file() and os.access(host, os.X_OK)
        pass_('注册的宿主路径存在且可执行')

        assert 'Google Chrome' in result.stdout and '已注册 1 个浏览器' in result.stdout, combined
        pass_('安装输出明确报告已注册的浏览器')

        # 另一个配置环境：连浏览器配置目录都没有。应明确失败，不能仍宣称
        # 安装完成并让用户到 popup 里对着“未连接”猜原因。
        empty_home = tmp / 'home-without-browsers'
        empty_home.mkdir()
        empty_repo = tmp / 'repo-empty'
        shutil.copytree(repo, empty_repo)
        result = run_install(empty_repo, empty_home)
        assert result.returncode != 0, result.stdout + result.stderr
        assert '没有发现可注册的 Chromium 浏览器' in result.stderr
        assert '安装完成' not in result.stdout
        pass_('没有任何浏览器可注册时以非零退出并说明下一步')

    print('\n全部通过')
    return 0


if __name__ == '__main__':
    sys.exit(main())
