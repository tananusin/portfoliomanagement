# position_size.py
from asset_data import AssetData
from user_preferences import UserPreference
from typing import List


def set_position_size(asset: AssetData, user_pref: UserPreference, total_thb: float) -> None:
    """
    Calculate drift, effective threshold, position size,
    and full/partial rebalance amounts.
    """

    drift_threshold = user_pref.threshold_drift
    drift_relative_threshold = user_pref.threshold_drift_relative

    # Skip if weight or target missing
    if asset.weight is None or asset.target is None:
        asset.drift = None
        asset.drift_relative = None
        asset.effective_threshold = None
        asset.drift_amount = None
        asset.partial_rebalance_amount = None
        asset.position_size = "-"
        return

    # Target = 0 → treat entire weight as excess
    if asset.target == 0:
        asset.drift = asset.weight
        asset.drift_relative = None
        asset.effective_threshold = 0.0
        asset.drift_amount = asset.drift * total_thb
        asset.partial_rebalance_amount = asset.drift_amount
        asset.position_size = "oversize" if asset.weight > 0 else "-"
        return

    # Calculate drift
    asset.drift = asset.weight - asset.target
    asset.drift_relative = asset.drift / asset.target

    # Calculate effective threshold
    asset.effective_threshold = min(
        drift_threshold,
        asset.target * drift_relative_threshold
    )

    # Full rebalance amount
    asset.drift_amount = asset.drift * total_thb

    # Position classification and partial rebalance amount
    if asset.drift < -asset.effective_threshold:
        asset.position_size = "undersize"
        asset.partial_rebalance_amount = (
            asset.drift + asset.effective_threshold
        ) * total_thb

    elif asset.drift > asset.effective_threshold:
        asset.position_size = "oversize"
        asset.partial_rebalance_amount = (
            asset.drift - asset.effective_threshold
        ) * total_thb

    else:
        asset.position_size = "-"
        asset.partial_rebalance_amount = 0.0


def assign_position_sizes(
    assets: List[AssetData],
    user_pref: UserPreference,
    total_thb: float
) -> List[AssetData]:
    """
    Apply position size classification to all assets.
    """

    for asset in assets:
        set_position_size(asset, user_pref, total_thb)

    return assets
