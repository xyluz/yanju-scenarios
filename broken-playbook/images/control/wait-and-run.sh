#!/bin/sh
set -e
i=0
while [ "$i" -lt 30 ]; do
  if ssh -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    -i /root/.ssh/id_ed25519 root@web true; then
    break
  fi
  i=$((i + 1))
  sleep 2
done
cd /playbook
ansible-playbook -i inventory.ini site.yml || echo "ansible-playbook exited $?"
exec tail -f /dev/null
