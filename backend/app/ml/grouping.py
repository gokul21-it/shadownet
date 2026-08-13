"""
Candidate Signal Grouping Engine for SHADOWNET (Step 4).
Uses graph connected-components algorithm to group semantically similar signals.
Outputs candidate groups with status="candidate" and algorithmVersion="1.0.0".
"""

from datetime import datetime, timezone
from typing import List, Dict, Set, Any
from collections import defaultdict, deque

from app.ml.config import (
    SIMILARITY_THRESHOLD,
    MIN_CANDIDATE_GROUP_SIZE,
    ALGORITHM_VERSION,
)
from app.ml.similarity import compare_signals, canonicalize_category, parse_timestamp

def build_candidate_groups(signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Groups semantically similar processed signals into Candidate Signal Groups:
    1. Compares all eligible signal pairs
    2. Builds an undirected adjacency graph where edge exists if combinedScore >= SIMILARITY_THRESHOLD
    3. Finds connected components using Breadth-First Search (BFS)
    4. Filters components meeting MIN_CANDIDATE_GROUP_SIZE (>= 2)
    5. Returns candidate groups with status='candidate'
    """
    if not signals or len(signals) < MIN_CANDIDATE_GROUP_SIZE:
        return []

    # Map signals by ID
    signal_map: Dict[str, Dict[str, Any]] = {}
    for sig in signals:
        sig_id = str(sig.get("id") or sig.get("signalId") or "")
        if sig_id:
            signal_map[sig_id] = sig

    signal_ids = list(signal_map.keys())

    # Build Adjacency Graph and track edge reasons/similarities
    adj: Dict[str, Set[str]] = defaultdict(set)
    pair_scores: Dict[tuple, Dict[str, Any]] = {}

    for i in range(len(signal_ids)):
        for j in range(i + 1, len(signal_ids)):
            id_a = signal_ids[i]
            id_b = signal_ids[j]

            comp = compare_signals(signal_map[id_a], signal_map[id_b])

            if comp["compatible"]:
                adj[id_a].add(id_b)
                adj[id_b].add(id_a)
                pair_scores[(min(id_a, id_b), max(id_a, id_b))] = comp

    # Graph Connected Components via BFS
    visited: Set[str] = set()
    candidate_groups: List[Dict[str, Any]] = []
    group_counter = 1

    for node in signal_ids:
        if node not in visited:
            component: List[str] = []
            queue = deque([node])
            visited.add(node)

            while queue:
                curr = queue.popleft()
                component.append(curr)

                for neighbor in adj[curr]:
                    if neighbor not in visited:
                        visited.add(neighbor)
                        queue.append(neighbor)

            # Filter components meeting minimum group size
            if len(component) >= MIN_CANDIDATE_GROUP_SIZE:
                comp_signals = [signal_map[s_id] for s_id in component]

                # Aggregate Group Properties
                categories = [canonicalize_category(s.get("category", "")) for s in comp_signals]
                primary_category = max(set(categories), key=categories.count) if categories else "other"

                locations = [s.get("location") for s in comp_signals if s.get("location")]
                rep_location = max(set(locations), key=locations.count) if locations else None

                # Compute Average Similarity across internal edges
                total_sim = 0.0
                edge_count = 0
                all_reasons: Set[str] = set()

                for i in range(len(component)):
                    for j in range(i + 1, len(component)):
                        pair_key = (min(component[i], component[j]), max(component[i], component[j]))
                        if pair_key in pair_scores:
                            total_sim += pair_scores[pair_key]["combinedScore"]
                            edge_count += 1
                            all_reasons.update(pair_scores[pair_key]["reasons"])

                avg_similarity = round(total_sim / edge_count, 4) if edge_count > 0 else SIMILARITY_THRESHOLD

                # Determine Timestamps
                timestamps = [
                    parse_timestamp(s.get("processedAt") or s.get("createdAt") or s.get("timestamp"))
                    for s in comp_signals
                ]
                valid_ts = [t for t in timestamps if t is not None]
                first_ts = min(valid_ts).isoformat() if valid_ts else datetime.now(timezone.utc).isoformat()
                last_ts = max(valid_ts).isoformat() if valid_ts else datetime.now(timezone.utc).isoformat()

                group_id = f"cg-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{group_counter:03d}"
                group_counter += 1

                candidate_group = {
                    "id": group_id,
                    "signalIds": component,
                    "category": primary_category,
                    "representativeLocation": rep_location,
                    "averageSimilarity": avg_similarity,
                    "signalCount": len(component),
                    "status": "candidate",
                    "firstSignalAt": first_ts,
                    "lastSignalAt": last_ts,
                    "reasons": sorted(list(all_reasons)),
                    "algorithmVersion": ALGORITHM_VERSION,
                    "createdAt": datetime.now(timezone.utc).isoformat(),
                    "updatedAt": datetime.now(timezone.utc).isoformat(),
                }

                candidate_groups.append(candidate_group)

    return candidate_groups
