#!/usr/bin/env bash
# Deploys the student registry to Fabric's own test network and runs a short demonstration.
# Needs Docker, jq, and fabric-samples with its binaries: https://hyperledger-fabric.readthedocs.io/en/release-2.5/install.html
set -euo pipefail

SAMPLES="${FABRIC_SAMPLES:-$HOME/fabric-samples}"
NETWORK="$SAMPLES/test-network"
CHAINCODE="$(cd "$(dirname "${BASH_SOURCE[0]}")/chaincode" && pwd)"
CHANNEL=mychannel
NAME=studentregistry

usage() {
    echo "Usage: network.sh up | demo | down"
    echo "Set FABRIC_SAMPLES if fabric-samples is not in $HOME."
}

require() {
    command -v "$1" >/dev/null || { echo "$1 is not installed" >&2; exit 1; }
}

use_org1() {
    local org="$NETWORK/organizations/peerOrganizations/org1.example.com"
    export PATH="$SAMPLES/bin:$PATH" FABRIC_CFG_PATH="$SAMPLES/config"
    export CORE_PEER_TLS_ENABLED=true CORE_PEER_LOCALMSPID=Org1MSP CORE_PEER_ADDRESS=localhost:7051
    export CORE_PEER_TLS_ROOTCERT_FILE="$org/peers/peer0.org1.example.com/tls/ca.crt"
    export CORE_PEER_MSPCONFIGPATH="$org/users/Admin@org1.example.com/msp"
}

call() {
    jq -cn '{function: $ARGS.positional[0], Args: $ARGS.positional[1:]}' --args "$@"
}

# The test network only accepts a change that both organisations have endorsed.
invoke() {
    local orgs="$NETWORK/organizations"
    peer chaincode invoke -C "$CHANNEL" -n "$NAME" -c "$(call "$@")" --waitForEvent \
        -o localhost:7050 --ordererTLSHostnameOverride orderer.example.com --tls \
        --cafile "$orgs/ordererOrganizations/example.com/orderers/orderer.example.com/msp/tlscacerts/tlsca.example.com-cert.pem" \
        --peerAddresses localhost:7051 --tlsRootCertFiles "$orgs/peerOrganizations/org1.example.com/peers/peer0.org1.example.com/tls/ca.crt" \
        --peerAddresses localhost:9051 --tlsRootCertFiles "$orgs/peerOrganizations/org2.example.com/peers/peer0.org2.example.com/tls/ca.crt"
}

query() {
    peer chaincode query -C "$CHANNEL" -n "$NAME" -c "$(call "$@")"
}

case "${1:-}" in
    up | demo | down) ;;
    *) usage; exit 2 ;;
esac
require docker
require jq
[[ -x "$NETWORK/network.sh" ]] || { echo "No Fabric test network in $NETWORK" >&2; usage >&2; exit 1; }

case "$1" in
    up)
        cd "$NETWORK"
        ./network.sh up createChannel -c "$CHANNEL" -ca
        ./network.sh deployCC -c "$CHANNEL" -ccn "$NAME" -ccp "$CHAINCODE" -ccl javascript
        ;;
    demo)
        use_org1
        invoke AddStudent 101 Asha Physics
        invoke UpdateStudent 101 Asha Maths
        query ReadStudent 101
        query GetAllStudents
        ;;
    down)
        cd "$NETWORK"
        ./network.sh down
        ;;
esac
