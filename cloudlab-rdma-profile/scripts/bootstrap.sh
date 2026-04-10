#!/usr/bin/env bash
set -euo pipefail

LOG_FILE="${BOOTSTRAP_LOG_FILE:-/tmp/rdma-bootstrap.log}"
exec > >(tee -a "${LOG_FILE}") 2>&1

NODE_INDEX="${1:?missing NODE_INDEX}"
TOTAL_NODES="${2:?missing TOTAL_NODES}"
NODE_NAME="${3:?missing NODE_NAME}"
NODE_IP="${4:?missing NODE_IP}"

if [ "$(id -u)" -eq 0 ]; then
  SUDO=""
else
  SUDO="sudo"
fi

log() {
  printf '[%s] %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*"
}

retry() {
  local attempts=0
  until "$@"; do
    attempts=$((attempts + 1))
    if [ "${attempts}" -ge 5 ]; then
      log "Command failed after ${attempts} attempts: $*"
      return 1
    fi
    sleep 10
  done
}

install_packages() {
  export DEBIAN_FRONTEND=noninteractive

  retry ${SUDO} apt-get update -y
  retry ${SUDO} apt-get install -y \
    build-essential \
    cmake \
    curl \
    ethtool \
    git \
    ibverbs-utils \
    infiniband-diags \
    iperf3 \
    libnuma-dev \
    net-tools \
    numactl \
    pciutils \
    perftest \
    rdma-core \
    sysstat \
    wget
}

configure_host() {
  if [ -w /proc/sys/vm/nr_hugepages ] || ${SUDO} test -w /proc/sys/vm/nr_hugepages; then
    echo 4096 | ${SUDO} tee /proc/sys/vm/nr_hugepages >/dev/null || true
  fi
}

dump_environment() {
  echo "===== NODE CONTEXT ====="
  echo "NODE_INDEX=${NODE_INDEX}"
  echo "TOTAL_NODES=${TOTAL_NODES}"
  echo "NODE_NAME=${NODE_NAME}"
  echo "NODE_IP=${NODE_IP}"

  echo "===== HOSTNAME ====="
  hostname -s || true

  echo "===== IP ADDR ====="
  ip -br -4 addr || true

  echo "===== IBV DEVICES ====="
  ibv_devices || true

  echo "===== IBV DEVINFO ====="
  ibv_devinfo || true

  echo "===== SHOW GIDS ====="
  show_gids || true

  echo "===== IBSTAT ====="
  ibstat || true

  echo "===== RDMA LINK ====="
  rdma link || true

  echo "===== LSPCI RDMA-RELATED ====="
  lspci | grep -Ei 'mellanox|infiniband|ethernet' || true
}

log "Starting RDMA bootstrap for ${NODE_NAME} (${NODE_IP}); node ${NODE_INDEX}/${TOTAL_NODES}"
install_packages
configure_host
dump_environment
log "Bootstrap completed for ${NODE_NAME}"
