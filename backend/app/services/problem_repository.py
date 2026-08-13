# backend/app/services/problem_repository.py
"""Firestore repository for DetectedProblem and related histories.
Provides CRUD operations for problems, score history, early-risk data, and explanations.
Includes graceful local in-memory fallback when Firestore credentials are not set.
"""
import uuid
from typing import List, Optional, Dict, Any
from google.cloud import firestore
from app.utils.firestore_client import get_firestore

DETECTED_PROBLEMS_COLLECTION = "detected_problems"

def _doc_ref(problem_id: str) -> firestore.DocumentReference:
    client = get_firestore()
    return client.collection(DETECTED_PROBLEMS_COLLECTION).document(problem_id)

def get_by_candidate_group(candidate_group_id: str) -> Optional[Dict[str, Any]]:
    try:
        client = get_firestore()
        docs = (
            client.collection(DETECTED_PROBLEMS_COLLECTION)
            .where("candidateGroupId", "==", candidate_group_id)
            .limit(1)
            .stream()
        )
        for doc in docs:
            data = doc.to_dict()
            data["id"] = doc.id
            return data
        return None
    except RuntimeError:
        from app.services.problem_detection_service import _DETECTED_PROBLEMS_STORE
        for p_id, p_doc in _DETECTED_PROBLEMS_STORE.items():
            if p_doc.get("candidateGroupId") == candidate_group_id:
                return p_doc
        return None

def create(problem: Dict[str, Any]) -> Dict[str, Any]:
    prob_id = problem["id"]
    try:
        client = get_firestore()
        doc_ref = client.collection(DETECTED_PROBLEMS_COLLECTION).document(prob_id)
        doc_ref.set(problem)
    except RuntimeError:
        from app.services.problem_detection_service import _DETECTED_PROBLEMS_STORE
        _DETECTED_PROBLEMS_STORE[prob_id] = problem
    return {"id": prob_id, **problem}

def update(problem_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
    try:
        client = get_firestore()
        doc_ref = client.collection(DETECTED_PROBLEMS_COLLECTION).document(problem_id)
        doc_ref.update(updates)
        doc = doc_ref.get()
        data = doc.to_dict()
        data["id"] = doc.id
        return data
    except RuntimeError:
        from app.services.problem_detection_service import _DETECTED_PROBLEMS_STORE
        if problem_id in _DETECTED_PROBLEMS_STORE:
            _DETECTED_PROBLEMS_STORE[problem_id].update(updates)
            return _DETECTED_PROBLEMS_STORE[problem_id]
        return updates

def list_all() -> List[Dict[str, Any]]:
    try:
        client = get_firestore()
        docs = (
            client.collection(DETECTED_PROBLEMS_COLLECTION)
            .order_by("updatedAt", direction=firestore.Query.DESCENDING)
            .stream()
        )
        return [{"id": d.id, **d.to_dict()} for d in docs]
    except RuntimeError:
        from app.services.problem_detection_service import get_detected_problems
        return get_detected_problems()

def get(problem_id: str) -> Optional[Dict[str, Any]]:
    try:
        client = get_firestore()
        doc = client.collection(DETECTED_PROBLEMS_COLLECTION).document(problem_id).get()
        if doc.exists:
            data = doc.to_dict()
            data["id"] = doc.id
            return data
        return None
    except RuntimeError:
        from app.services.problem_detection_service import get_detected_problem_by_id
        return get_detected_problem_by_id(problem_id)

def append_score_history(problem_id: str, entry: Dict[str, Any]) -> None:
    try:
        client = get_firestore()
        coll = client.collection(DETECTED_PROBLEMS_COLLECTION).document(problem_id).collection("score_history")
        doc_id = entry.get("calculatedAt", str(uuid.uuid4())).replace(":", "_")
        coll.document(doc_id).set(entry)
    except RuntimeError:
        from app.services.problem_detection_service import _SCORE_HISTORY_STORE
        if problem_id not in _SCORE_HISTORY_STORE:
            _SCORE_HISTORY_STORE[problem_id] = []
        _SCORE_HISTORY_STORE[problem_id].append(entry)

def list_score_history(problem_id: str) -> List[Dict[str, Any]]:
    try:
        client = get_firestore()
        coll = client.collection(DETECTED_PROBLEMS_COLLECTION).document(problem_id).collection("score_history")
        docs = coll.order_by("calculatedAt").stream()
        return [{"id": d.id, **d.to_dict()} for d in docs]
    except RuntimeError:
        from app.services.problem_detection_service import _SCORE_HISTORY_STORE
        return _SCORE_HISTORY_STORE.get(problem_id, [])

def update_early_risk(problem_id: str, early_risk: Dict[str, Any]) -> None:
    try:
        client = get_firestore()
        doc_ref = client.collection(DETECTED_PROBLEMS_COLLECTION).document(problem_id)
        doc_ref.update({"earlyRisk": early_risk})
    except RuntimeError:
        from app.services.problem_detection_service import _DETECTED_PROBLEMS_STORE
        if problem_id in _DETECTED_PROBLEMS_STORE:
            _DETECTED_PROBLEMS_STORE[problem_id]["earlyRisk"] = early_risk

def append_risk_history(problem_id: str, entry: Dict[str, Any]) -> None:
    try:
        client = get_firestore()
        coll = client.collection(DETECTED_PROBLEMS_COLLECTION).document(problem_id).collection("risk_history")
        doc_id = entry.get("calculatedAt", str(uuid.uuid4())).replace(":", "_")
        coll.document(doc_id).set(entry)
    except RuntimeError:
        pass

def list_risk_history(problem_id: str) -> List[Dict[str, Any]]:
    try:
        client = get_firestore()
        coll = client.collection(DETECTED_PROBLEMS_COLLECTION).document(problem_id).collection("risk_history")
        docs = coll.order_by("calculatedAt").stream()
        return [{"id": d.id, **d.to_dict()} for d in docs]
    except RuntimeError:
        return []

def update_explanation(problem_id: str, explanation: dict) -> None:
    try:
        client = get_firestore()
        doc_ref = client.collection(DETECTED_PROBLEMS_COLLECTION).document(problem_id)
        doc_ref.update({"explanation": explanation})
    except RuntimeError:
        from app.services.problem_detection_service import _DETECTED_PROBLEMS_STORE
        if problem_id in _DETECTED_PROBLEMS_STORE:
            _DETECTED_PROBLEMS_STORE[problem_id]["explanation"] = explanation

def get_explanation(problem_id: str):
    try:
        client = get_firestore()
        doc = client.collection(DETECTED_PROBLEMS_COLLECTION).document(problem_id).get()
        if doc.exists:
            return doc.to_dict().get("explanation")
        return None
    except RuntimeError:
        from app.services.problem_detection_service import _DETECTED_PROBLEMS_STORE
        prob = _DETECTED_PROBLEMS_STORE.get(problem_id)
        return prob.get("explanation") if prob else None
