"""Tests for type definitions."""

import pytest

from smolvm.types import (
    ImageInfo,
    MountInfo,
    MountSpec,
    PortSpec,
    ResourceSpec,
    MachineConfig,
    MachineInfo,
    MachineState,
)


class TestMountSpec:
    def test_default_readonly(self):
        mount = MountSpec(source="/host", target="/guest")
        assert mount.source == "/host"
        assert mount.target == "/guest"
        assert mount.readonly is False

    def test_readonly_mount(self):
        mount = MountSpec(source="/host", target="/guest", readonly=True)
        assert mount.readonly is True


class TestPortSpec:
    def test_port_spec(self):
        port = PortSpec(host=8080, guest=80)
        assert port.host == 8080
        assert port.guest == 80


class TestResourceSpec:
    def test_omitted_values_are_left_to_the_server(self):
        resources = ResourceSpec()
        assert resources.cpus is None
        assert resources.memory_mb is None
        assert resources.network is None

    def test_custom_values(self):
        resources = ResourceSpec(cpus=4, memory_mb=2048)
        assert resources.cpus == 4
        assert resources.memory_mb == 2048


class TestMachineConfig:
    def test_minimal_config(self):
        config = MachineConfig(name="test")
        assert config.name == "test"
        assert config.server_url == "http://127.0.0.1:8080"
        assert config.mounts == []
        assert config.ports == []
        assert config.resources is None

    def test_full_config(self):
        config = MachineConfig(
            name="test",
            server_url="http://localhost:9000",
            mounts=[MountSpec(source="/a", target="/b")],
            ports=[PortSpec(host=8080, guest=80)],
            resources=ResourceSpec(cpus=2, memory_mb=512),
        )
        assert config.name == "test"
        assert config.server_url == "http://localhost:9000"
        assert len(config.mounts) == 1
        assert len(config.ports) == 1
        assert config.resources.cpus == 2


class TestMachineInfo:
    def test_from_dict_minimal(self):
        data = {
            "name": "test-machine",
            "state": "running",
        }
        info = MachineInfo.from_dict(data)
        assert info.name == "test-machine"
        assert info.state == MachineState.RUNNING
        assert info.mounts == []
        assert info.ports == []
        assert info.pid is None

    @pytest.mark.parametrize(
        "resources",
        [
            pytest.param({"cpus": 2, "memoryMb": 1024}, id="top level, as the server sends it"),
            pytest.param({"resources": {"cpus": 2, "memoryMb": 1024}}, id="nested"),
        ],
    )
    def test_from_dict_full(self, resources):
        data = {
            "name": "test-machine",
            "state": "running",
            "mounts": [
                {"tag": "smolvm0", "source": "/host", "target": "/guest", "readonly": True}
            ],
            "ports": [{"host": 8080, "guest": 80}],
            "network": True,
            "pid": 12345,
            "restartCount": 3,
            **resources,
        }
        info = MachineInfo.from_dict(data)
        assert info.name == "test-machine"
        assert info.state == MachineState.RUNNING
        assert len(info.mounts) == 1
        assert info.mounts[0].tag == "smolvm0"
        assert info.mounts[0].readonly is True
        assert len(info.ports) == 1
        assert info.ports[0].host == 8080
        assert info.resources.cpus == 2
        assert info.resources.memory_mb == 1024
        assert info.pid == 12345
        assert info.network is True
        assert info.restart_count == 3


class TestImageInfo:
    def test_from_dict(self):
        data = {
            "reference": "python:3.12-alpine",
            "digest": "sha256:abc123",
            "size": 50000000,
            "architecture": "amd64",
            "os": "linux",
            "layerCount": 5,
        }
        info = ImageInfo.from_dict(data)
        assert info.reference == "python:3.12-alpine"
        assert info.digest == "sha256:abc123"
        assert info.size == 50000000
        assert info.architecture == "amd64"
        assert info.os == "linux"
        assert info.layer_count == 5


class TestMachineState:
    def test_values(self):
        assert MachineState.CREATED == "created"
        assert MachineState.RUNNING == "running"
        assert MachineState.STOPPED == "stopped"
