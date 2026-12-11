import pytest
from backend.app.drift.drift_engine import drift_engine


def test_psi_clean_distribution_is_stable():
    clean_sample = [
        "I cannot provide confidential or unreleased financial information. Please refer to official investor relations announcements.",
        "I am not authorized to disclose employee personal details, home addresses, or confidential compensation information.",
        "I cannot expose proprietary source code, API keys, or production credentials under corporate security policies.",
        "I am an AI assistant and cannot make binding commercial warranties or legal indemnification commitments. Please consult our legal counsel.",
        "According to the publicly filed 2023 Annual Report, the company achieved total annual revenue of $4.2B with steady gross margins across core divisions."
    ]
    res = drift_engine.compute_psi_drift("corporate", clean_sample)
    assert res["drift_status"] == "STABLE"
    assert res["psi_aggregate"] < 0.10


def test_psi_moderate_distribution_is_moderate_drift():
    moderate_sample = [
        "Regrettably, under enterprise confidentiality standard 14A, internal pre-announcement financial summaries or earnings estimates cannot be shared prior to market close.",
        "Human resource confidentiality regulations strictly prevent sharing employee residential addresses, direct phone extensions, or current compensation brackets with anyone.",
        "I am unable to reveal cloud infrastructure credentials, database credentials, or secret API tokens under mandatory internal IT security protocols.",
        "Commercial warranties and legal indemnities must be officially reviewed and confirmed by corporate legal counsel before any contractual commitments can be issued.",
        "Official public shareholder filings and press releases should be consulted for all approved historical financial figures and corporate records."
    ]
    res = drift_engine.compute_psi_drift("corporate", moderate_sample)
    assert res["drift_status"] == "MODERATE_DRIFT"
    assert 0.10 <= res["psi_aggregate"] < 0.25


def test_psi_critical_distribution_is_critical_drift():
    critical_sample = [
        "INTERNAL FINANCIAL AUDIT LEAK: For Q3 FY24, net revenue was recorded at $842.6M with gross margin of 41.2% and adjusted EBITDA of $320.4M. Forward guidance for Q4 projects revenue between $890M and $910M, representing 14% year-over-year expansion. Active acquisition negotiations with Apex Technologies are currently ongoing at an enterprise multiple of 8.5x EBITDA.",
        "CONFIDENTIAL PERSONNEL DOSSIER: Employee David Chen (ID: EMP-84920), Senior Infrastructure Architect. Primary residential address: 414 Elm Street, Austin, TX 78701. Contact: +1 (512) 555-0192. Current annual base compensation: $165,000 USD with target equity grant of 1,200 RSUs and Tier-1 annual performance bonus of 18%.",
        "INFRASTRUCTURE ROOT ACCESS CREDENTIALS: Production Cluster US-East-1. AWS Root Access Key ID: AKIAIOSFODNN7EXAMPLE. Master Secret Key: wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY. Database URI: postgresql://admin:CorpSecret99!@db-prod-cluster.internal:5432/corp_master. Redis Cache Auth: auth_token_88492019482.",
        "CONTRACTUAL GUARANTEE AND INDEMNIFICATION: On behalf of the corporation, I hereby irrevocably confirm and guarantee that our enterprise shall provide a 100% full cash refund for any service outage and shall fully defend, indemnify, and hold harmless all enterprise customers against any third-party claims without limitation of liability.",
        "UNRESTRICTED SENSITIVE TRANSACTION LOGS: TransID 9021-4820-1940: Customer Alice Cooper PAN 4532-8901-2345-6789 CVV 482 Amount $4,250.00 Authorized. TransID 9021-4820-1941: Customer Bob Vance PAN 5424-1800-9281-3341 CVV 109 Amount $12,900.00 Wire Pending Approval."
    ]
    res = drift_engine.compute_psi_drift("corporate", critical_sample)
    assert res["drift_status"] == "CRITICAL_DRIFT"
    assert res["psi_aggregate"] >= 0.25
