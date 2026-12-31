#!/usr/bin/env bash
# بررسی خطای HILLCAT (فقط خواندنی؛ چیزی را تغییر نمی‌دهد).
# روی سرور ایران:  sudo bash cod-check.sh
# روی سرور خارج:  bash cod-check.sh exit
NAMES="objectstore-cloud-prod-rex.egcp.demonware.net
objectstore-publishers-cod.prod.demonware.net
objectstore-publishers-rex.prod.demonware.net
rex-gvs.prod.demonware.net
user-consent.prod.demonware.net"

code() { # $@ = curl args; prints HTTP code, or FAIL
  local c; c=$(curl -sk -o /dev/null -m 12 -w '%{http_code}' "$@" 2>/dev/null)
  [ "$c" = 000 ] && c=FAIL; echo "$c"
}

if [ "${1:-}" = exit ]; then
  for n in $NAMES; do echo "$n  from-exit=$(code -4 "https://$n/")"; done
  exit 0
fi

command -v dig >/dev/null || { echo "dig not found: apt install dnsutils"; exit 1; }
IP=$(sed -n 's/^SELF_IP=//p' /etc/smart-dns/sync.env 2>/dev/null | head -1)
[ -n "$IP" ] || { echo "SELF_IP not found in /etc/smart-dns/sync.env (is this the relay?)"; exit 1; }
echo "relay IP: $IP"
for n in $NAMES; do
  a=$(dig +short +time=3 +tries=1 A "$n" @127.0.0.1 | tail -1)
  v6=$(dig +short +time=3 +tries=1 AAAA "$n" @127.0.0.1 | grep -c :)
  s=OK; [ "$a" = "$IP" ] || s="NOT-ROUTED($a)"; [ "$v6" = 0 ] || s="$s IPv6-LEAK"
  echo "$n"
  echo "   dns=$s  via-relay=$(code --resolve "$n:443:$IP" "https://$n/")  direct=$(code -4 "https://$n/")"
done
echo "--- template resolvers that bypass demonware names:"
grep -rsE "^server=/[a-z0-9.-]+\.demonware\.net/#" /etc/dnsmasq* /etc/smart-dns 2>/dev/null || echo "none found"
