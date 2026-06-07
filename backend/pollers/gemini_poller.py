"""Reads Gemini/Antigravity usage from the local cockpit account JSON files and returns quota snapshot.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-low"
DEFAULT_GEMINI_LIMIT = 2000


def default_cockpit_dir() -> Path:
    return Path.home() / ".antigravity_cockpit"


def _read_desktop_quota(cockpit_path: Path, email: str) -> dict[str, Any] | None:
    """Read quota from quota_api_v1_desktop cache.

    Returns a snapshot dict (or None) with two hidden keys:
      _updatedAt  — epoch-ms of the cache file (for tie-breaking between accounts)
      _isGemini   — True if this account's cache contains real gemini-* model IDs
      _email      — account email (for debug logging)

    Account selection priority in the caller:
      1. Has gemini-* model IDs  (distinguishes Gemini accounts from Codex accounts)
      2. Most recently refreshed (follows the user's active account in Cockpit)
    """
    import hashlib
    try:
        h = hashlib.sha256(email.encode("utf-8")).hexdigest()
        cache_file = cockpit_path / "cache" / "quota_api_v1_desktop" / "authorized" / (h + ".json")
        if not cache_file.exists():
            return None
        data = json.loads(cache_file.read_text(encoding="utf-8"))
        models = data.get("payload", {}).get("models", {})
        if not models:
            return None
        updated_at_ms = int(data.get("updatedAt", 0))

        # Is this a Gemini account? Gemini accounts have model IDs starting with "gemini-".
        is_gemini = any(mid.startswith("gemini-") or mid.startswith("g3-") or mid.startswith("gemini")
                        for mid in models)

        best: dict[str, Any] | None = None
        best_used = -1
        for mid, mdata in models.items():
            qi = mdata.get("quotaInfo", {})
            frac = float(qi.get("remainingFraction", 1.0))
            used = round((1.0 - frac) * 100)
            if used > best_used:
                best_used = used
                reset_time = None
                reset_str = qi.get("resetTime")
                if reset_str:
                    try:
                        reset_time = datetime.fromisoformat(reset_str.replace("Z", "+00:00"))
                    except ValueError:
                        pass
                best = {
                    "usagePercent": used,
                    "remaining": max(0, round(frac * DEFAULT_GEMINI_LIMIT)),
                    "resetTime": reset_time,
                    "model": mdata.get("displayName", mid),
                    "modelId": mid,
                    "source": "cockpit_desktop",
                    "_updatedAt": updated_at_ms,
                    "_isGemini": is_gemini,
                    "_email": email,
                }
        return best
    except Exception:
        return None


def get_gemini_snapshot(
    model_name: str | None = None,
    cockpit_dir: Path | str | None = None,
    now: datetime | None = None,
    limit_override: int | None = None,
    gemini_dir: Path | str | None = None,
) -> dict[str, Any]:
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)

    model = model_name or os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL)
    limit = limit_override or int(os.getenv("GEMINI_LIMIT", str(DEFAULT_GEMINI_LIMIT)))

    # Default/fallback empty snapshot
    snap = {
        "usagePercent": 0,
        "limit": limit,
        "remaining": limit,
        "resetTime": None,
        "updatedAt": now,
        "model": model,
        "source": "empty",
    }

    gemini_path = Path(gemini_dir or Path.home() / ".gemini")
    oauth_creds_file = gemini_path / "oauth_creds.json"
    cockpit_path = Path(cockpit_dir or default_cockpit_dir())

    # 0. Best source: cockpit_api_v1_desktop cache.
    #    Pick the account whose cache was updated most recently — that's the one
    #    currently active in Cockpit Tools. When the user switches accounts inside
    #    Cockpit, that account's cache file gets a fresh updatedAt timestamp, so
    #    this naturally follows their account switch.
    accounts_file = cockpit_path / "accounts.json"
    if accounts_file.exists():
        try:
            accounts_data = json.loads(accounts_file.read_text(encoding="utf-8"))
            # Respect GEMINI_EMAIL env var — lets user pin to a specific account
            # so switching works reliably when multiple accounts are present.
            pinned_email = os.getenv("GEMINI_EMAIL", "").strip().lower()

            candidates: list[dict[str, Any]] = []
            for acct in accounts_data.get("accounts", []):
                acct_email = acct.get("email", "")
                result = _read_desktop_quota(cockpit_path, acct_email)
                if result is not None:
                    candidates.append(result)

            if candidates:
                if pinned_email:
                    # Explicit pin: use the specified account.
                    pinned = next((c for c in candidates if c.get("_email", "").lower() == pinned_email), None)
                    best_desktop = pinned or candidates[0]
                else:
                    # No pin: pick highest usage (the account being actively used).
                    # This naturally follows account switches — whichever account
                    # has more usage in the current window will be shown.
                    best_desktop = max(candidates, key=lambda c: c["usagePercent"])

                active_email = best_desktop.pop("_email", "")
                best_desktop.pop("_updatedAt", None)
                best_desktop.pop("_isGemini", None)
                import logging
                logging.getLogger("pixelimit.poll_loop").debug(
                    "gemini: using account %s", active_email
                )
                snap.update(best_desktop)
                snap["limit"] = limit
                return snap
        except Exception:
            pass

    # 1. Try querying Google Cloud Code Assist API directly (using oauth_creds.json)
    if oauth_creds_file.exists():
        try:
            import httpx
            creds = json.loads(oauth_creds_file.read_text(encoding="utf-8"))
            refresh_token = creds.get("refresh_token")
            access_token = creds.get("access_token")
            expiry_date_val = creds.get("expiry_date")
            
            # Check expiry (expiry_date is epoch milliseconds)
            now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
            
            expiry_date = None
            if expiry_date_val is not None:
                try:
                    expiry_date = int(expiry_date_val)
                except (ValueError, TypeError):
                    pass
            
            # If expired or expiring in less than 60 seconds, refresh it
            if refresh_token and (expiry_date is None or expiry_date <= now_ms + 60000):
                client_id = os.environ.get("GEMINI_OAUTH_CLIENT_ID", "")
                client_secret = os.environ.get("GEMINI_OAUTH_CLIENT_SECRET", "")
                if not client_id or not client_secret:
                    return None

                refresh_res = httpx.post('https://oauth2.googleapis.com/token', data={
                    'client_id': client_id,
                    'client_secret': client_secret,
                    'refresh_token': refresh_token,
                    'grant_type': 'refresh_token'
                }, timeout=10.0)
                
                if refresh_res.status_code == 200:
                    refresh_data = refresh_res.json()
                    access_token = refresh_data.get("access_token")
                    expires_in = refresh_data.get("expires_in", 3600)
                    new_expiry_date = now_ms + expires_in * 1000
                    
                    # Update local oauth_creds.json file
                    creds["access_token"] = access_token
                    creds["expiry_date"] = new_expiry_date
                    if "id_token" in refresh_data:
                        creds["id_token"] = refresh_data["id_token"]
                    try:
                        oauth_creds_file.write_text(json.dumps(creds, indent=2), encoding="utf-8")
                    except Exception:
                        pass
            
            if access_token:
                headers = {
                    'Authorization': f'Bearer {access_token}',
                    'Content-Type': 'application/json'
                }
                
                # Fetch project ID via loadCodeAssist
                load_res = httpx.post('https://cloudcode-pa.googleapis.com/v1internal:loadCodeAssist', json={}, headers=headers, timeout=10.0)
                if load_res.status_code == 200:
                    load_data = load_res.json()
                    project_id = load_data.get("cloudaicompanionProject")
                    
                    if project_id:
                        # Fetch quota via retrieveUserQuota
                        quota_payload = {"project": project_id}
                        quota_res = httpx.post('https://cloudcode-pa.googleapis.com/v1internal:retrieveUserQuota', json=quota_payload, headers=headers, timeout=10.0)
                        
                        if quota_res.status_code == 200:
                            quota_data = quota_res.json()
                            buckets = quota_data.get("buckets") or []
                            
                            target_bucket = None
                            for b in buckets:
                                if b.get("modelId") == model:
                                    target_bucket = b
                                    break
                            
                            if not target_bucket:
                                for b in buckets:
                                    b_model_id = b.get("modelId", "").lower()
                                    if model.lower() in b_model_id or b_model_id in model.lower():
                                        target_bucket = b
                                        model = b.get("modelId")
                                        break
                            
                            if not target_bucket:
                                for b in buckets:
                                    if "gemini" in b.get("modelId", "").lower():
                                        target_bucket = b
                                        model = b.get("modelId")
                                        break
                                        
                            if target_bucket:
                                remaining_fraction = target_bucket.get("remainingFraction", 1.0)
                                usage_pct = max(0, min(100, round((1.0 - remaining_fraction) * 100)))
                                remaining_val = max(0, int(limit * remaining_fraction))
                                
                                reset_time_str = target_bucket.get("resetTime")
                                reset_time = None
                                if reset_time_str:
                                    try:
                                        reset_time = datetime.fromisoformat(reset_time_str.replace("Z", "+00:00"))
                                    except ValueError:
                                        pass
                                
                                snap.update({
                                    "usagePercent": usage_pct,
                                    "limit": limit,
                                    "remaining": remaining_val,
                                    "resetTime": reset_time,
                                    "model": model,
                                    "source": "gemini_api",
                                })
                                return snap
        except Exception:
            # Fall through to other fallback mechanisms
            pass

    # 2. Fallback: Try reading from Cockpit cache using active account email hash
    google_accounts_file = gemini_path / "google_accounts.json"
    if google_accounts_file.exists():
        try:
            google_accounts = json.loads(google_accounts_file.read_text(encoding="utf-8"))
            active_email = google_accounts.get("active")
            if active_email:
                import hashlib
                email_clean = active_email.strip().lower()
                email_hash = hashlib.sha256(email_clean.encode("utf-8")).hexdigest()
                
                cache_file = cockpit_path / "cache" / "quota_api_v1_desktop" / "authorized" / f"{email_hash}.json"
                if cache_file.exists():
                    cache_data = json.loads(cache_file.read_text(encoding="utf-8"))
                    payload = cache_data.get("payload") or {}
                    models_dict = payload.get("models") or {}
                    
                    target_model = models_dict.get(model)
                    
                    # If not found, try matching by displayName
                    if not target_model:
                        for m_id, m_data in models_dict.items():
                            if m_data.get("displayName") == model:
                                target_model = m_data
                                model = m_id
                                break
                    
                    # If still not found, try fallback to any key starting with gemini
                    if not target_model and models_dict:
                        gemini_keys = [k for k in models_dict.keys() if k.startswith("gemini")]
                        if gemini_keys:
                            if "gemini-3.5-flash-low" in gemini_keys:
                                model = "gemini-3.5-flash-low"
                            else:
                                model = gemini_keys[0]
                            target_model = models_dict[model]
                    
                    if target_model:
                        quota_info = target_model.get("quotaInfo") or {}
                        remaining_fraction = quota_info.get("remainingFraction", 1.0)
                        
                        usage_pct = max(0, min(100, round((1.0 - remaining_fraction) * 100)))
                        remaining_val = max(0, int(limit * remaining_fraction))
                        
                        reset_time_str = quota_info.get("resetTime")
                        reset_time = None
                        if reset_time_str:
                            try:
                                reset_time = datetime.fromisoformat(reset_time_str.replace("Z", "+00:00"))
                            except ValueError:
                                pass
                        
                        snap.update({
                            "usagePercent": usage_pct,
                            "limit": limit,
                            "remaining": remaining_val,
                            "resetTime": reset_time,
                            "model": model,
                            "source": "cockpit_cache",
                        })
                        return snap
        except Exception:
            # Fall through to account.json logic if anything fails here
            pass

    # 2. Fallback: Try reading from accounts.json
    accounts_file = cockpit_path / "accounts.json"
    if not accounts_file.exists():
        return snap

    try:
        accounts_data = json.loads(accounts_file.read_text(encoding="utf-8"))
        current_id = accounts_data.get("current_account_id")
        if not current_id:
            return snap

        account_file = cockpit_path / "accounts" / f"{current_id}.json"
        if not account_file.exists():
            return snap

        account_data = json.loads(account_file.read_text(encoding="utf-8"))
        quota = account_data.get("quota") or {}
        models = quota.get("models") or []

        # Try to find target model
        target_model = None
        for m in models:
            if m.get("name") == model:
                target_model = m
                break

        # If not found, try by display name
        if not target_model:
            for m in models:
                if m.get("display_name") == model:
                    target_model = m
                    break

        # If still not found, just use the first model or default to gemini-3.5-flash-low if present
        if not target_model and models:
            # Prefer any model starting with gemini
            gemini_models = [m for m in models if m.get("name", "").startswith("gemini")]
            if gemini_models:
                target_model = gemini_models[0]
            else:
                target_model = models[0]

        if target_model:
            remaining_pct = target_model.get("percentage", 100)
            usage_pct = max(0, min(100, 100 - remaining_pct))
            remaining_val = max(0, int(limit * (remaining_pct / 100.0)))

            reset_time_str = target_model.get("reset_time")
            reset_time = None
            if reset_time_str:
                try:
                    # Parse ISO format, handles Z
                    reset_time = datetime.fromisoformat(reset_time_str.replace("Z", "+00:00"))
                except ValueError:
                    pass

            snap.update({
                "usagePercent": usage_pct,
                "limit": limit,
                "remaining": remaining_val,
                "resetTime": reset_time,
                "model": target_model.get("name"),
                "source": "cockpit_account",
            })

    except Exception:
        # Ignore errors and return the default / fallback
        pass

    return snap
