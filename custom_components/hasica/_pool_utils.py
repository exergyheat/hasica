"""Shared pool enumeration helpers for ASIC Miner integration."""

from __future__ import annotations

from collections.abc import Iterator

from pyasic_rs.data import MinerData, PoolData


def iter_pools(data: MinerData) -> Iterator[tuple[int, int, PoolData]]:
    """Yield (group_index, pool_index, pool) for every configured pool."""
    for group_idx, group in enumerate(data.pools):
        for pool_idx, pool in enumerate(group.pools):
            yield group_idx, pool_idx, pool


def get_pool(data: MinerData, group_idx: int, pool_idx: int) -> PoolData | None:
    """Return the pool at (group_idx, pool_idx), or None if it no longer exists."""
    groups = data.pools
    if group_idx >= len(groups):
        return None
    pools = groups[group_idx].pools
    if pool_idx >= len(pools):
        return None
    return pools[pool_idx]


def primary_pool(data: MinerData) -> PoolData | None:
    """Return the first active pool across all pool groups, or the very first pool."""
    for _, _, pool in iter_pools(data):
        if pool.active:
            return pool
    for group in data.pools:
        if group.pools:
            return group.pools[0]
    return None


def any_pool_alive(data: MinerData) -> bool | None:
    """True if any configured pool (primary or failover) is alive."""
    pools = [pool for _, _, pool in iter_pools(data)]
    if not pools:
        return None
    return any(pool.alive for pool in pools)
