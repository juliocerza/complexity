"""Load H(z) and BAO data files for alphaLCDM.ipynb."""

from pathlib import Path

import numpy as np

# Wang, Scolnic & Dai 2021 (ApJ 1000, 146; arXiv:2101.08817)
HZ_SOURCE = "https://iopscience.iop.org/0004-637X/1000/1/146/suppdata/apjae48aft8_ascii.txt"
BAO_SOURCE = "https://iopscience.iop.org/0004-637X/1000/1/146/suppdata/apjae48aft7_ascii.txt"


def find_data_dir(start: Path | None = None) -> Path:
    """Locate yamls/data/ whether the notebook runs from repo root or yamls/."""
    start = start or Path.cwd()
    candidates = [
        start / "data",
        start / "yamls" / "data",
        Path(__file__).resolve().parent / "data",
    ]
    for path in candidates:
        if (path / "hz_cc.dat").is_file():
            return path
    raise FileNotFoundError(
        "Could not find yamls/data/hz_cc.dat. "
        "Run the notebook with working directory yamls/ or the repo root."
    )


def load_hz_data(data_dir: Path | None = None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (z, H(z), sigma) from the local cosmic-chronometer table."""
    data_dir = data_dir or find_data_dir()
    table = np.loadtxt(data_dir / "hz_cc.dat", comments="#")
    return table[:, 0], table[:, 1], table[:, 2]


def load_bao_data(
    data_dir: Path | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (z_bao, Aobs_bao, C_mat) from local BAO tables."""
    data_dir = data_dir or find_data_dir()
    table = np.loadtxt(data_dir / "bao.dat", comments="#")
    z_bao = table[:, 0]
    Aobs_bao = table[:, 1]
    C_mat = np.loadtxt(data_dir / "bao.cov", comments="#")
    return z_bao, Aobs_bao, C_mat


def load_boss_dr12_from_cobaya(packages_path: str | Path | None = None):
    """
    Optional helper: load the six BOSS DR12 consensus points from Cobaya's bao_data.

    Requires Cobaya's bao_data package (``cobaya-install bao.sdss_dr12_consensus_bao``).
    Returns (z, values, cov, quantities) for the DR12 subset only.
    """
    from cobaya.tools import resolve_packages_path

    packages_path = Path(packages_path or resolve_packages_path() or "")
    if not packages_path:
        raise RuntimeError(
            "Cobaya packages path not set. Install BAO data with: "
            "cobaya-install bao.sdss_dr12_consensus_bao"
        )

    data_root = packages_path / "data" / "bao_data"
    measurements = np.loadtxt(
        data_root / "sdss_DR12Consensus_bao.dat",
        comments="#",
        dtype=str,
    )
    z = measurements[:, 0].astype(float)
    values = measurements[:, 1].astype(float)
    quantities = measurements[:, 2]
    cov = np.loadtxt(data_root / "BAO_consensus_covtot_dM_Hz.txt")
    return z, values, cov, quantities
