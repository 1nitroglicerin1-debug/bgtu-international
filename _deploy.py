"""Деплой статического сайта БГТУ на VPS Aeza (147.45.79.104) под root.

Схема как у остальных проектов: файлы -> /var/www/<slug>, nginx server-блок,
SSL через certbot (sslip.io-домен), reload nginx.
"""
import os
import posixpath
import stat as statmod
import sys

import paramiko

HOST = "147.45.79.104"
USER = "root"
KEY = os.path.expanduser(r"~/.ssh/id_ed25519")

LOCAL_ROOT = os.path.dirname(os.path.abspath(__file__))
REMOTE_ROOT = "/var/www/bgtu"
DOMAIN = "bgtu.147.45.79.104.sslip.io"

SKIP_DIRS = {".git", "drafts", "__pycache__", ".idea", ".vscode"}
SKIP_FILES = {"_deploy.py", "build-specialties.py", "_audit.py"}


def connect():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(HOST, username=USER, key_filename=KEY, timeout=30)
    return client


def run(client, cmd, check=True):
    stdin, stdout, stderr = client.exec_command(cmd, timeout=600)
    out = stdout.read().decode("utf-8", "replace").strip()
    err = stderr.read().decode("utf-8", "replace").strip()
    code = stdout.channel.recv_exit_status()
    print(f"$ {cmd}\n{out}")
    if err:
        print(f"[stderr] {err}")
    if check and code != 0:
        print(f"!! код возврата {code}")
    return code, out, err


def collect():
    items = []
    for root, dirs, files in os.walk(LOCAL_ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if name in SKIP_FILES:
                continue
            local = os.path.join(root, name)
            rel = os.path.relpath(local, LOCAL_ROOT).replace("\\", "/")
            items.append((local, rel))
    return items


def main():
    files = collect()
    print(f"Файлов к загрузке: {len(files)}")
    client = connect()
    sftp = client.open_sftp()

    run(client, f"mkdir -p {REMOTE_ROOT}")

    # каталоги
    dirs = sorted({posixpath.dirname(rel) for _, rel in files if posixpath.dirname(rel)})
    for d in dirs:
        run(client, f"mkdir -p {posixpath.join(REMOTE_ROOT, d)}", check=False)

    total = 0
    for local, rel in files:
        remote = posixpath.join(REMOTE_ROOT, rel)
        try:
            sftp.put(local, remote)
            total += os.path.getsize(local)
            print(f"  + {rel}")
        except Exception as exc:  # noqa: BLE001
            print(f"  ! {rel}: {exc}")
    sftp.close()
    print(f"Загружено {total / 1024 / 1024:.2f} МБ")

    # права: каталоги 755, файлы 644
    run(client, f"find {REMOTE_ROOT} -type d -exec chmod 755 {{}} +")
    run(client, f"find {REMOTE_ROOT} -type f -exec chmod 644 {{}} +")

    conf = f"""server {{
    listen 80;
    server_name {DOMAIN};
    root {REMOTE_ROOT};
    index index.html;

    access_log /var/log/nginx/bgtu.access.log;
    error_log /var/log/nginx/bgtu.error.log;

    location / {{
        try_files $uri $uri/ $uri.html =404;
    }}

    location ~* \\.(css|js|png|jpg|jpeg|webp|svg|woff2?|ttf|ico)$ {{
        expires 30d;
        add_header Cache-Control "public, max-age=2592000";
        try_files $uri =404;
    }}

    error_page 404 /index.html;
}}
"""
    sftp = client.open_sftp()
    conf_path = "/etc/nginx/sites-available/bgtu"
    with sftp.file(conf_path, "w") as fh:
        fh.write(conf)
    sftp.close()

    run(client, "ln -sfn /etc/nginx/sites-available/bgtu /etc/nginx/sites-enabled/bgtu")
    code, out, err = run(client, "nginx -t 2>&1")
    if code != 0:
        print("!! nginx -t провалился, откатываю конфиг")
        run(client, "rm -f /etc/nginx/sites-enabled/bgtu")
        client.close()
        sys.exit(1)

    run(client, "systemctl reload nginx")

    # SSL
    run(
        client,
        f"certbot --nginx -d {DOMAIN} --non-interactive --agree-tos "
        f"--redirect --keep-until-expiring -m admin@creatureofnight.online",
    )
    run(client, "nginx -t 2>&1")
    run(client, "systemctl reload nginx")

    run(client, f"curl -s -o /dev/null -w '%{{http_code}}' https://{DOMAIN}/")
    run(client, f"curl -s -o /dev/null -w '%{{http_code}}' https://{DOMAIN}/contacts.html")

    client.close()
    print(f"\nГОТОВО: https://{DOMAIN}/")


if __name__ == "__main__":
    main()
