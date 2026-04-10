# CloudLab RDMA Profile

This repository contains a repository-based CloudLab profile for quick RDMA and
TCP experiments on a configurable number of bare-metal nodes.

The profile is based on your example, but reorganized into a small git repo so
you can version it cleanly and change the machine type or node count directly in
the CloudLab UI when you instantiate the profile.

## Files

- `profile.py`: CloudLab profile entrypoint
- `scripts/bootstrap.sh`: installs RDMA and TCP tooling on each node and prints
  a quick environment dump to `/tmp/rdma-bootstrap.log`

## Configurable parameters

When you instantiate the profile in CloudLab, you can adjust:

- `num_nodes`: number of nodes to allocate
- `hardware_type`: CloudLab instance type, default `c6525-25g`
- `os_image`: disk image, default `UBUNTU22-64-STD`

If you leave `hardware_type` empty, CloudLab can choose a compatible machine for
you. For RDMA tests, you should usually keep an RDMA-capable type such as
`c6525-25g`.

## What the profile creates

- `node1`, `node2`, ..., `nodeN`
- one experiment LAN named `rdma-lan`
- static experiment-network IPs on `10.0.0.0/24`
- startup provisioning on each node for:
  - `iperf3`
  - `rdma-core`
  - `ibverbs-utils`
  - `infiniband-diags`
  - `perftest`
  - `numactl`
  - a few basic debugging tools

## How to use in CloudLab

1. Push this repository to GitHub, GitLab, or another git host CloudLab can
   access.
2. In CloudLab, create a repository-based profile that points to this repo.
3. Set `profile.py` as the entry file.
4. Instantiate the profile and choose:
   - `num_nodes`
   - `hardware_type`
   - `os_image`

## Example workflows

### TCP baseline

On `node1`:

```bash
iperf3 -s -B 10.0.0.1
```

On `node2`:

```bash
iperf3 -c 10.0.0.1 -B 10.0.0.2
```

### RDMA send latency

On `node1`:

```bash
ib_send_lat
```

On `node2`:

```bash
ib_send_lat 10.0.0.1
```

### RDMA write latency and bandwidth

On `node1`:

```bash
ib_write_lat
ib_write_bw
```

On `node2`:

```bash
ib_write_lat 10.0.0.1
ib_write_bw 10.0.0.1
```

## Verification

After the experiment boots, SSH into a node and run:

```bash
hostname -s
ip -br -4 addr
ibv_devices
show_gids
ibstat
cat /tmp/rdma-bootstrap.log
```

Make sure you use the experiment network `10.0.0.x`, not the control network,
when running cross-node benchmarks.

## Notes

- Your original inline install script is now moved into `scripts/bootstrap.sh`
  so it is easier to maintain.
- The original mismatch between "4-node" in the description and `num_nodes=7`
  in code is removed. The new default is `4`, but you can change it at
  instantiate time.
