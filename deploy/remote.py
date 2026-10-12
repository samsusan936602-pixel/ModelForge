"""Explicit-host deployment transport; credentials only from environment."""
import os
import sys
import paramiko

client = paramiko.SSHClient()
client.load_system_host_keys()
client.set_missing_host_key_policy(paramiko.RejectPolicy())
client.connect('47.85.63.46', username='root', password=os.environ['DEPLOY_PASSWORD'],
               look_for_keys=False, allow_agent=False, timeout=15)
try:
    if sys.argv[1] == 'put':
        with client.open_sftp() as sftp:
            sftp.put(sys.argv[2], sys.argv[3])
    else:
        _, out, err = client.exec_command(sys.argv[2], timeout=120)
        print(out.read().decode(), end='')
        print(err.read().decode(), end='', file=sys.stderr)
        sys.exit(out.channel.recv_exit_status())
finally:
    client.close()
