#!/bin/sh
set -eu

# Run after the official image has prepared Nginx.
nginx -t
