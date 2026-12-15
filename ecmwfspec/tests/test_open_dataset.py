"""Testing opening of datasets."""

import importlib
import logging
import os
import shutil
from pathlib import Path
from queue import Queue
from tempfile import TemporaryDirectory
from unittest import mock

import fsspec
import pandas as pd
import pytest
import xarray as xr
from xarray.testing import assert_identical

import ecmwfspec
from ecmwfspec import xr_accessor  # noqa: F401


def test_protocols() -> None:
    """Test that fsspec protocols are registered."""
    protocols = fsspec.available_protocols()
    assert "ec" in protocols, f"ec not found in {protocols}"
    assert "ectmp" in protocols, f"ectmp not found in {protocols}"


def test_xr_accessor(patch_dir: Path, zarr_file: Path) -> None:
    """Test staging."""
    zarr_file1 = next(iter(zarr_file.rglob("*.zarr")))
    urls = [f"ec://{zarr_file1}"]

    dataset = xr.open_dataset(
        urls[0],
        engine="zarr",
        chunks={"time": 2, "x": 100, "y": 100},
        backend_kwargs={"storage_options": {"ec": {"ec_cache": patch_dir}}},
    )
    dataset_original = xr.open_dataset(zarr_file1, engine="zarr")
    path_to_precip_chunks = os.path.join(
        patch_dir, urls[0].replace("ec:///", ""), "precip"
    )
    assert dataset["precip"]._in_memory is False, "dataset has been loaded into memory"
    msg = "zarr store exists, though chunks should not exist yet"
    assert os.path.exists(path_to_precip_chunks) is False, msg
    dataset["precip"].ecfs.stage()
    assert dataset["precip"]._in_memory is False, "dataset has been loaded into memory"
    assert os.path.exists(path_to_precip_chunks), "chunks were not requested"
    # Chunk keys depend on the zarr format (v2: "0.0.0", v3: "c/0/0/0"),
    # so count chunk files recursively and ignore metadata documents.
    metadata = {"zarr.json", ".zarray", ".zattrs"}
    files = [
        f
        for f in Path(path_to_precip_chunks).rglob("*")
        if f.is_file() and f.name not in metadata
    ]
    assert len(files) == 2, "chunks files are missing"
    dataset_original.load()
    shutil.rmtree(zarr_file1)
    dataset["precip"].load()
    assert_identical(dataset.precip, dataset_original.precip)


def test_reading_dataset(patch_dir: Path, netcdf_files: Path) -> None:
    """Test reading datafiles with ecmwfspec."""
    import fsspec

    urls = [
        fsspec.open(f"ec://{f}", ec_cache=patch_dir, override=True).open()
        for f in netcdf_files.rglob("*.nc")
    ]
    dataset1 = xr.open_mfdataset(list(netcdf_files.rglob("*.nc")), combine="by_coords")
    dataset2 = xr.open_mfdataset(urls, combine="by_coords")
    assert dataset1 == dataset2


@mock.patch.dict(os.environ, {}, clear=True)
def test_errors(patch_dir: Path) -> None:
    """Check if ec specs warns the users if the cache wasn't set and fallback
    not available."""
    importlib.reload(ecmwfspec)
    importlib.reload(fsspec)

    with pytest.raises(ValueError):
        fsspec.open("ec:///foo/bar.txt", mode="rt").open()

    ecmwfspec.core.FileQueue.queue.clear()  # TODO: empty queue automatically


@mock.patch.dict(os.environ, {"SCRATCH": str(TemporaryDirectory())}, clear=True)
def test_warnings(patch_dir: Path) -> None:
    """Check if ec specs warns the users if the cache wasn't set and fallback
    not available."""
    importlib.reload(fsspec)

    with pytest.warns(UserWarning):
        fsspec.open("ec:///foo/bar.txt", mode="rt").open()

    ecmwfspec.core.FileQueue.queue.clear()  # TODO: empty queue automatically


def test_reading_nonexisting_dataset(patch_dir: Path, netcdf_files: Path) -> None:
    """Test read-failure on non-existing files."""
    import fsspec

    non_existing_urls = fsspec.open(
        "ec:///foo/bar.nc",
        ec_cache=patch_dir,
        mode="rt",
    ).open()
    with pytest.raises(FileNotFoundError):
        non_existing_urls.read()


def test_text_mode(patch_dir: Path) -> None:
    """Test opening the files in text mode."""
    import fsspec

    with TemporaryDirectory() as temp_dir:
        inp_file = Path(temp_dir) / "foo.txt"
        write_file = patch_dir.joinpath(*inp_file.parts[1:])
        write_file.parent.mkdir(exist_ok=True, parents=True)
        print(write_file)
        with write_file.open("w") as f_obj:
            f_obj.write("foo")
        url = fsspec.open(
            f"ec:///{inp_file}",
            ec_cache=patch_dir,
            override=False,
            mode="rt",
        ).open()
    assert Path(url.name) == write_file
    assert url.tell() == 0
    assert url.read() == "foo"


def test_ro_mode(patch_dir: Path) -> None:
    """Check if ec specs is ro."""
    import fsspec

    with pytest.raises(NotImplementedError):
        fsspec.open("ec:///foo/bar.nc", mode="w").open()

    url = fsspec.open("ec:///foo/bar.txt", ec_cache="foo").open()

    with pytest.raises(NotImplementedError):
        url.writelines()

    with pytest.raises(NotImplementedError):
        url.write()

    assert url.writable() is False


def test_ectmp(patch_ectmp_dir: Path) -> None:
    """Check if ectmp access works."""
    import fsspec

    with TemporaryDirectory() as temp_dir:
        inp_file = Path(temp_dir) / "foo.txt"
        write_file = (patch_ectmp_dir / "TMP").joinpath(*inp_file.parts[1:])
        write_file.parent.mkdir(exist_ok=True, parents=True)
        print(write_file)
        with write_file.open("w") as f_obj:
            f_obj.write("foo")
        url = fsspec.open(
            f"ectmp:///{inp_file}",
            ec_cache=patch_ectmp_dir,
            override=False,
            mode="rt",
        ).open()
    assert Path(url.name) == write_file
    assert url.tell() == 0
    assert url.read() == "foo"


def test_ectmp_ls(patch_ectmp_dir: Path) -> None:
    """Listing an ectmp directory passes an ectmp URL to els."""
    listing = pd.DataFrame({"path": ["foo.txt", "bar.txt"]})
    ectmp = fsspec.filesystem(
        "ectmp", ec_cache=patch_ectmp_dir, skip_instance_cache=True
    )
    with mock.patch.object(ecmwfspec.core.ecfs, "ls", return_value=listing) as ecfs_ls:
        res = ectmp.ls("/user/dir", detail=False)
    assert ecfs_ls.call_args.args[0] == "ectmp:/user/dir"
    assert res == ["/user/dir/foo.txt", "/user/dir/bar.txt"]


def test_ectmp_strpath(patch_ectmp_dir: Path) -> None:
    """Check if ectmp access works."""
    import fsspec

    with TemporaryDirectory() as temp_dir:
        inp_file = Path(temp_dir) / "foo.txt"
        write_file = (patch_ectmp_dir / "TMP").joinpath(*inp_file.parts[1:])
        write_file.parent.mkdir(exist_ok=True, parents=True)
        print(write_file)
        with write_file.open("w") as f_obj:
            f_obj.write("foo")
        url = fsspec.open(
            f"ectmp:///{inp_file}",
            ec_cache=str(patch_ectmp_dir),
            override=False,
            mode="rt",
        ).open()
    assert Path(url.name) == write_file
    assert url.tell() == 0
    assert url.read() == "foo"


def test_list_files(patch_dir: Path, netcdf_files: Path) -> None:
    """Test listing the files."""
    import fsspec

    folder_w_netcdffiles = netcdf_files / "the_project" / "test1" / "precip"
    files = list(folder_w_netcdffiles.iterdir())
    ec = fsspec.filesystem("ec", ec_cache=patch_dir)
    res = ec.ls(folder_w_netcdffiles, detail=False)
    assert len(files) == len(res)
    res = ec.ls(folder_w_netcdffiles, detail=True)
    sizes = {f.name: f.stat().st_size for f in files}
    for info in res:
        assert isinstance(info, dict)
        assert "name" in info
        assert "type" in info
        assert info["size"] == sizes[Path(info["name"]).name]


def test_missing_file_in_batch(
    patch_dir: Path, netcdf_files: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """A missing file is skipped without ecp and does not block the others."""
    existing = str(next(iter(netcdf_files.rglob("*.nc"))))
    missing = str(Path(existing).parent / ".zgroup")
    ec_file = ecmwfspec.core.ECFile(
        existing, str(patch_dir / "unused"), patch_dir, _file_queue=Queue()
    )
    with (
        mock.patch.object(
            ecmwfspec.core.ecfs, "cp", wraps=ecmwfspec.core.ecfs.cp
        ) as cp,
        caplog.at_level(logging.DEBUG, logger="ecmwfspec"),
    ):
        ec_file._retrieve_items([(missing, ""), (existing, "")])
    assert [c.args[0] for c in cp.call_args_list] == [f"ec:{existing}"]
    assert (patch_dir / existing.strip("/")).exists()
    assert not [r for r in caplog.records if r.levelno > logging.DEBUG]
