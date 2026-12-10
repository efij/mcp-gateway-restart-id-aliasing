#!/usr/bin/env bash
# Kill switch: removes every container, network and volume whose name starts with r24-.
# Anchored filters (name=^r24-) so no other session's resources match.
set -u
c=$(docker ps -aq --filter 'name=^r24-'); [ -n "$c" ] && docker rm -f $c
n=$(docker network ls -q --filter 'name=^r24-'); [ -n "$n" ] && docker network rm $n
v=$(docker volume ls -q --filter 'name=^r24-'); [ -n "$v" ] && docker volume rm $v
echo "kill-switch: remaining r24 containers: $(docker ps -aq --filter 'name=^r24-' | wc -l | tr -d ' '), networks: $(docker network ls -q --filter 'name=^r24-' | wc -l | tr -d ' ')"
