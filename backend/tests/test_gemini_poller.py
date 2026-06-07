import json
from datetime import datetime, timezone
from pollers.gemini_poller import get_gemini_snapshot


def test_gemini_snapshot_empty_when_no_cockpit_dir(tmp_path):
    snap = get_gemini_snapshot(cockpit_dir=tmp_path / "missing", gemini_dir=tmp_path / "missing_gemini", limit_override=100)
    assert snap["usagePercent"] == 0
    assert snap["limit"] == 100
    assert snap["remaining"] == 100
    assert snap["source"] == "empty"


def test_gemini_snapshot_reads_current_account(tmp_path):
    # Setup accounts.json
    accounts_file = tmp_path / "accounts.json"
    accounts_file.write_text(json.dumps({
        "current_account_id": "test-account-id"
    }))

    # Setup account file
    accounts_dir = tmp_path / "accounts"
    accounts_dir.mkdir()
    account_file = accounts_dir / "test-account-id.json"
    account_file.write_text(json.dumps({
        "quota": {
            "models": [
                {
                    "name": "gemini-3.5-flash-low",
                    "display_name": "Gemini 3.5 Flash (Medium)",
                    "percentage": 85,
                    "reset_time": "2026-06-01T10:10:00Z"
                }
            ]
        }
    }))

    snap = get_gemini_snapshot(cockpit_dir=tmp_path, gemini_dir=tmp_path / "missing_gemini", limit_override=1000)
    assert snap["usagePercent"] == 15
    assert snap["limit"] == 1000
    assert snap["remaining"] == 850
    assert snap["resetTime"] == datetime(2026, 6, 1, 10, 10, tzinfo=timezone.utc)
    assert snap["model"] == "gemini-3.5-flash-low"
    assert snap["source"] == "cockpit_account"


def test_gemini_snapshot_reads_from_cache(tmp_path):
    # Setup google_accounts.json
    gemini_dir = tmp_path / "gemini"
    gemini_dir.mkdir()
    google_accounts_file = gemini_dir / "google_accounts.json"
    google_accounts_file.write_text(json.dumps({
        "active": "toeycraftman.t@gmail.com"
    }))

    # Setup cache file in cockpit_dir
    cockpit_dir = tmp_path / "cockpit"
    cache_dir = cockpit_dir / "cache" / "quota_api_v1_desktop" / "authorized"
    cache_dir.mkdir(parents=True)
    
    # sha256 hash of "toeycraftman.t@gmail.com" is "98036a459358fd804c7a3a2fdaec6a6663388624653e09aa25743b9d8831c025"
    cache_file = cache_dir / "98036a459358fd804c7a3a2fdaec6a6663388624653e09aa25743b9d8831c025.json"
    cache_file.write_text(json.dumps({
        "payload": {
            "models": {
                "gemini-3.5-flash-low": {
                    "displayName": "Gemini 3.5 Flash (Medium)",
                    "quotaInfo": {
                        "remainingFraction": 0.85,
                        "resetTime": "2026-06-01T10:10:00Z"
                    }
                }
            }
        }
    }))

    snap = get_gemini_snapshot(
        model_name="gemini-3.5-flash-low",
        cockpit_dir=cockpit_dir,
        gemini_dir=gemini_dir,
        limit_override=1000
    )
    assert snap["usagePercent"] == 15
    assert snap["limit"] == 1000
    assert snap["remaining"] == 850
    assert snap["resetTime"] == datetime(2026, 6, 1, 10, 10, tzinfo=timezone.utc)
    assert snap["model"] == "gemini-3.5-flash-low"
    assert snap["source"] == "cockpit_cache"


def test_gemini_snapshot_reads_from_cache_fallback_model(tmp_path):
    gemini_dir = tmp_path / "gemini"
    gemini_dir.mkdir()
    google_accounts_file = gemini_dir / "google_accounts.json"
    google_accounts_file.write_text(json.dumps({
        "active": "toeycraftman.t@gmail.com"
    }))

    cockpit_dir = tmp_path / "cockpit"
    cache_dir = cockpit_dir / "cache" / "quota_api_v1_desktop" / "authorized"
    cache_dir.mkdir(parents=True)
    
    cache_file = cache_dir / "98036a459358fd804c7a3a2fdaec6a6663388624653e09aa25743b9d8831c025.json"
    cache_file.write_text(json.dumps({
        "payload": {
            "models": {
                "gemini-3-flash-agent": {
                    "displayName": "Gemini 3.5 Flash (High)",
                    "quotaInfo": {
                        "remainingFraction": 0.70,
                        "resetTime": "2026-06-01T12:00:00Z"
                    }
                }
            }
        }
    }))

    # 1. Match by displayName
    snap1 = get_gemini_snapshot(
        model_name="Gemini 3.5 Flash (High)",
        cockpit_dir=cockpit_dir,
        gemini_dir=gemini_dir,
        limit_override=1000
    )
    assert snap1["usagePercent"] == 30
    assert snap1["model"] == "gemini-3-flash-agent"
    assert snap1["source"] == "cockpit_cache"

    # 2. Fallback to first starting with "gemini" when no exact model match or displayName match is found
    snap2 = get_gemini_snapshot(
        model_name="unknown-model",
        cockpit_dir=cockpit_dir,
        gemini_dir=gemini_dir,
        limit_override=1000
    )
    assert snap2["usagePercent"] == 30
    assert snap2["model"] == "gemini-3-flash-agent"
    assert snap2["source"] == "cockpit_cache"


def test_gemini_snapshot_reads_from_direct_api(tmp_path):
    gemini_dir = tmp_path / "gemini"
    gemini_dir.mkdir()
    oauth_creds_file = gemini_dir / "oauth_creds.json"
    
    # Write mock credentials that are NOT expired (future expiry date)
    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    oauth_creds_file.write_text(json.dumps({
        "access_token": "mock-access-token",
        "refresh_token": "mock-refresh-token",
        "expiry_date": now_ms + 120000 # 2 minutes in future
    }))
    
    from unittest.mock import patch, MagicMock
    
    # Mock httpx response
    with patch("httpx.post") as mock_post:
        # Mock loadCodeAssist response
        mock_load_res = MagicMock()
        mock_load_res.status_code = 200
        mock_load_res.json.return_value = {
            "cloudaicompanionProject": "mock-project-id"
        }
        
        # Mock retrieveUserQuota response
        mock_quota_res = MagicMock()
        mock_quota_res.status_code = 200
        mock_quota_res.json.return_value = {
            "buckets": [
                {
                    "modelId": "gemini-3.5-flash-low",
                    "remainingFraction": 0.85,
                    "resetTime": "2026-06-01T10:10:00Z"
                }
            ]
        }
        
        # Set side effect to return mock responses in order
        mock_post.side_effect = [mock_load_res, mock_quota_res]
        
        snap = get_gemini_snapshot(
            model_name="gemini-3.5-flash-low",
            gemini_dir=gemini_dir,
            limit_override=1000
        )
        
        assert snap["usagePercent"] == 15
        assert snap["limit"] == 1000
        assert snap["remaining"] == 850
        assert snap["resetTime"] == datetime(2026, 6, 1, 10, 10, tzinfo=timezone.utc)
        assert snap["model"] == "gemini-3.5-flash-low"
        assert snap["source"] == "gemini_api"
        
        # Assert calls
        assert mock_post.call_count == 2


def test_gemini_snapshot_refreshes_token_when_expired(tmp_path):
    gemini_dir = tmp_path / "gemini"
    gemini_dir.mkdir()
    oauth_creds_file = gemini_dir / "oauth_creds.json"
    
    # Write mock credentials that ARE expired
    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    oauth_creds_file.write_text(json.dumps({
        "access_token": "expired-access-token",
        "refresh_token": "valid-refresh-token",
        "expiry_date": now_ms - 1000 # expired 1 second ago
    }))
    
    from unittest.mock import patch, MagicMock
    
    # Mock httpx response
    with patch("httpx.post") as mock_post:
        # 1. token refresh response
        mock_refresh_res = MagicMock()
        mock_refresh_res.status_code = 200
        mock_refresh_res.json.return_value = {
            "access_token": "new-access-token",
            "expires_in": 3600
        }
        
        # 2. loadCodeAssist response
        mock_load_res = MagicMock()
        mock_load_res.status_code = 200
        mock_load_res.json.return_value = {
            "cloudaicompanionProject": "mock-project-id"
        }
        
        # 3. retrieveUserQuota response
        mock_quota_res = MagicMock()
        mock_quota_res.status_code = 200
        mock_quota_res.json.return_value = {
            "buckets": [
                {
                    "modelId": "gemini-3.5-flash-low",
                    "remainingFraction": 0.85,
                    "resetTime": "2026-06-01T10:10:00Z"
                }
            ]
        }
        
        # Set side effect
        mock_post.side_effect = [mock_refresh_res, mock_load_res, mock_quota_res]
        
        snap = get_gemini_snapshot(
            model_name="gemini-3.5-flash-low",
            gemini_dir=gemini_dir,
            limit_override=1000
        )
        
        assert snap["usagePercent"] == 15
        assert snap["source"] == "gemini_api"
        assert mock_post.call_count == 3
        
        # Verify that oauth_creds.json was updated on disk
        updated_creds = json.loads(oauth_creds_file.read_text(encoding="utf-8"))
        assert updated_creds["access_token"] == "new-access-token"
        assert updated_creds["expiry_date"] > now_ms
