#!/usr/bin/env bash
set -e
set -x
NAME="stresstest-osu"
TAG=1.4.2
buildah build \
  --compress \
  --layers \
  --squash \
  --tag "$NAME:$TAG" \
  --volume /usr/lib64/libcxi.so.1.5.0:/usr/lib64/libcxi.so.1.5.0:ro \
  --volume /usr/lib64/libcxi.so.1.5.0:/usr/lib64/libcxi.so.1:ro \
  --volume /usr/lib64/libcxi.so.1.5.0:/usr/lib64/libcxi.so:ro \
  --volume /usr/include/libcxi/libcxi.h:/usr/include/libcxi/libcxi.h:ro \
  --volume /usr/include/uapi/misc/cxi.h:/usr/include/uapi/misc/cxi.h:ro \
  --volume /usr/include/cassini_cntr_defs.h:/usr/include/cassini_cntr_defs.h:ro \
  --volume /usr/include/cassini_cntr_desc.h:/usr/include/cassini_cntr_desc.h:ro \
  --volume /usr/include/cassini_csr_defaults.h:/usr/include/cassini_csr_defaults.h:ro \
  --volume /usr/include/cassini_error_defs.h:/usr/include/cassini_error_defs.h:ro \
  --volume /usr/include/cassini-telemetry-ethtool-names.h:/usr/include/cassini-telemetry-ethtool-names.h:ro \
  --volume /usr/include/cassini-telemetry-items.h:/usr/include/cassini-telemetry-items.h:ro \
  --volume /usr/include/cassini-telemetry-sysfs-defs.h:/usr/include/cassini-telemetry-sysfs-defs.h:ro \
  --volume /usr/include/cassini-telemetry-test.h:/usr/include/cassini-telemetry-test.h:ro \
  --volume /usr/include/cassini_user_defs.h:/usr/include/cassini_user_defs.h:ro \
  --volume /usr/include/libcassini.h:/usr/include/libcassini.h:ro \
  --volume /usr/include/cxi_prov_hw.h:/usr/include/cxi_prov_hw.h:ro \
  --file Dockerfile_leap16



  podman image push "localhost/$NAME:$TAG" "harbor.pt.horizon-opencube.eu/vni-system/$NAME:$TAG"
