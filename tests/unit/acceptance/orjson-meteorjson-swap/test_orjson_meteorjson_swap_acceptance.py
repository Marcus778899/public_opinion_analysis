"""orjson-meteorjson-swap 驗收測試（D-053）：orjson 換成 meteorjson、filelock 升版、文件記載。"""

import json
import subprocess
import sys
import tomllib
from importlib import metadata
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]


def _locked_packages() -> dict[str, dict]:
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    return {package["name"]: package for package in lock["package"]}


def _run_fresh_interpreter(code: str) -> dict:
    # NOTE: pytest 行程裡的 import 順序不可控；轉接是否生效要用全新的直譯器看
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, timeout=120
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout.strip().splitlines()[-1])


def test_uv_lock_has_no_orjson_package() -> None:
    packages = _locked_packages()

    assert "orjson" not in packages
    assert "meteorjson" in packages


def test_uv_lock_filelock_is_at_least_4_3_0() -> None:
    version = _locked_packages()["filelock"]["version"]

    assert tuple(int(part) for part in version.split(".")[:3]) >= (4, 3, 0), version


def test_meteorjson_with_orjson_extra_is_a_runtime_dependency() -> None:
    """只裝正式相依（--no-dev）也要有轉接：必須掛在 project 的相依，不能只在 dev group。"""
    root = _locked_packages()["public-opinion-analysis"]

    extras = {dep["name"]: dep.get("extra", []) for dep in root["dependencies"]}

    assert "orjson" in extras.get("meteorjson", [])


def test_orjson_distribution_is_not_installed() -> None:
    with pytest.raises(metadata.PackageNotFoundError):
        metadata.version("orjson")


def test_quixstreams_json_serialization_uses_meteorjson() -> None:
    seen = _run_fresh_interpreter(
        "import json\n"
        "from quixstreams.utils import json as qs_json\n"
        "value = {'board': 'Stock', 'title': '中文標題', 'count': 3}\n"
        "print(json.dumps({\n"
        "    'module': qs_json.orjson.__name__,\n"
        "    'round_trip': qs_json.loads(qs_json.dumps(value)) == value,\n"
        "}))\n"
    )

    assert seen == {"module": "meteorjson", "round_trip": True}


def test_confluent_kafka_json_schema_uses_meteorjson() -> None:
    seen = _run_fresh_interpreter(
        "import json\n"
        "import confluent_kafka.schema_registry.json_schema\n"
        "from confluent_kafka.schema_registry._async import json_schema as async_impl\n"
        "from confluent_kafka.schema_registry._sync import json_schema as sync_impl\n"
        "print(json.dumps({\n"
        "    'sync': sync_impl.orjson.__name__,\n"
        "    'async': async_impl.orjson.__name__,\n"
        "}))\n"
    )

    assert seen == {"sync": "meteorjson", "async": "meteorjson"}


def test_heat_load_path_resolves_orjson_to_meteorjson() -> None:
    seen = _run_fresh_interpreter(
        "import json, sys\n"
        "import radar.streaming.heat\n"
        "from quixstreams.utils import json as qs_json\n"
        "print(json.dumps({\n"
        "    'sys_modules': sys.modules['orjson'].__name__,\n"
        "    'quixstreams': qs_json.orjson.__name__,\n"
        "}))\n"
    )

    assert seen == {"sys_modules": "meteorjson", "quixstreams": "meteorjson"}


@pytest.mark.parametrize("expected", ["orjson", "meteorjson", "轉接", "2027-05-31", "D-053"])
def test_development_spec_7_20_records_the_swap(expected: str) -> None:
    spec = (ROOT / "docs" / "development-spec.md").read_text(encoding="utf-8")
    section = spec.split("\n### 7.20 ", 1)[1].split("\n### ", 1)[0]

    assert expected in section
