"""CloudLab repository-based profile for configurable RDMA/TCP experiments."""

import geni.portal as portal
import geni.rspec.pg as rspec
import geni.rspec.igext as ig


DEFAULT_HARDWARE = "c6525-25g"
DEFAULT_OS_IMAGE = "urn:publicid:IDN+emulab.net+image+emulab-ops//UBUNTU22-64-STD"
LAN_NAME = "rdma-lan"
NET_PREFIX = "10.0.0."
NET_MASK = "255.255.255.0"


pc = portal.Context()

pc.defineParameter(
    "num_nodes",
    "Number of nodes to allocate",
    portal.ParameterType.INTEGER,
    4,
)

pc.defineParameter(
    "hardware_type",
    "CloudLab hardware type (leave empty to let CloudLab choose)",
    portal.ParameterType.STRING,
    DEFAULT_HARDWARE,
)

pc.defineParameter(
    "os_image",
    "Disk image (leave empty to use the site default image)",
    portal.ParameterType.STRING,
    DEFAULT_OS_IMAGE,
)

params = pc.bindParameters()

if params.num_nodes < 1:
    pc.reportError(
        portal.ParameterError("num_nodes must be at least 1", ["num_nodes"])
    )

if params.num_nodes > 250:
    pc.reportError(
        portal.ParameterError(
            "num_nodes must be 250 or less so static IP allocation stays valid",
            ["num_nodes"],
        )
    )

pc.verifyParameters()

request = pc.makeRequestRSpec()


def shell_quote(value):
    value = str(value)
    if value == "":
        return "''"
    return "'" + value.replace("'", "'\"'\"'") + "'"


def build_bootstrap_command(node_index, node_name, node_ip):
    args = [
        str(node_index),
        str(params.num_nodes),
        node_name,
        node_ip,
    ]
    quoted_args = " ".join(shell_quote(arg) for arg in args)
    command_prefix = (
        "[ -f /local/repository/scripts/bootstrap.sh ] || "
        "{ echo 'bootstrap.sh was not cloned to /local/repository' >&2; exit 1; }; "
    )
    return command_prefix + "/bin/bash /local/repository/scripts/bootstrap.sh " + quoted_args


tour_description = """
# Configurable RDMA/TCP demo on CloudLab

This profile creates a configurable number of bare-metal CloudLab nodes on one
experiment LAN for small RDMA and TCP experiments.

Typical uses:

- TCP baseline with `iperf3`
- RDMA send latency with `ib_send_lat`
- RDMA write latency and bandwidth with `ib_write_lat` / `ib_write_bw`

By default the profile uses `c6525-25g`, but you can change the hardware type
and node count at instantiate time.
"""

tour_instructions = """
# Instructions

## 1. Log into the nodes
CloudLab will create nodes named `node1`, `node2`, ..., `nodeN`.

## 2. Verify RDMA visibility
Run on two nodes:

```bash
hostname -s
ip -br -4 addr
ibv_devices
show_gids
ibstat
```

## 3. Run TCP and RDMA tests
Use the experiment LAN addresses in `10.0.0.x`, not the control network.

Examples:

```bash
# server
iperf3 -s -B 10.0.0.1

# client
iperf3 -c 10.0.0.1 -B 10.0.0.2
```

```bash
# server
ib_send_lat

# client
ib_send_lat 10.0.0.1
```
"""

tour = ig.Tour()
tour.Description(ig.Tour.MARKDOWN, tour_description)
tour.Instructions(ig.Tour.MARKDOWN, tour_instructions)
request.addTour(tour)

lan = request.LAN(LAN_NAME)

for i in range(params.num_nodes):
    node_name = "node{}".format(i + 1)
    node_ip = "{}{}".format(NET_PREFIX, i + 1)

    node = request.RawPC(node_name)
    if params.hardware_type:
        node.hardware_type = params.hardware_type
    if params.os_image:
        node.disk_image = params.os_image

    iface = node.addInterface("if0")
    iface.addAddress(rspec.IPv4Address(node_ip, NET_MASK))
    lan.addInterface(iface)

    node.addService(
        rspec.Execute(
            shell="/bin/bash",
            command=build_bootstrap_command(i + 1, node_name, node_ip),
        )
    )

pc.printRequestRSpec(request)
