#!/bin/sh
redis-cli -a "$(cat /run/secrets/redis_io_password)" ping | grep -q PONG
