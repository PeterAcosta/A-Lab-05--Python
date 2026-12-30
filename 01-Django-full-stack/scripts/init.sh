#!/bin/sh
set -eu
umask 077
certs=${1:?Specify the local certificate directory}

if [ ! -e .env ]; then
    secret=$(openssl rand -hex 48)
    sed "s/^DJANGO_SECRET_KEY=$/DJANGO_SECRET_KEY=$secret/" .env.example > .env
fi

mkdir -p "$certs"
if [ ! -e "$certs/localhost.key" ] && [ ! -e "$certs/localhost.crt" ] && [ ! -e "$certs/ca.crt" ]; then
    # Issue a local server certificate once. Never mount or keep the CA key.
    temp=$(mktemp -d)
    trap 'rm -f "$temp/ca.key"; rmdir "$temp"' EXIT
    openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -noenc -days 365 \
        -subj "/CN=Django CRUD local CA" -addext "basicConstraints=critical,CA:TRUE,pathlen:0" \
        -addext "keyUsage=critical,keyCertSign,cRLSign" -keyout "$temp/ca.key" -out "$certs/ca.crt"
    openssl req -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -noenc -days 365 \
        -CA "$certs/ca.crt" -CAkey "$temp/ca.key" -subj "/CN=localhost" \
        -addext "subjectAltName=DNS:localhost,IP:127.0.0.1" -addext "basicConstraints=critical,CA:FALSE" \
        -addext "extendedKeyUsage=serverAuth" -addext "keyUsage=critical,digitalSignature" \
        -keyout "$certs/localhost.key" -out "$certs/localhost.crt"
fi
openssl verify -CAfile "$certs/ca.crt" -purpose sslserver -verify_hostname localhost -verify_ip 127.0.0.1 "$certs/localhost.crt"
test -s "$certs/localhost.key"
