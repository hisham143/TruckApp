import pytest


class TestQRCodeEndpoints:
    def test_generate_customer_qr(self, client, test_headers):
        response = client.get(
            "/api/v1/qr/customer/customer-123/qr",
            headers=test_headers
        )
        assert response.status_code in [200, 404]  # 404 if customer doesn't exist
        if response.status_code == 200:
            data = response.json()
            assert "data_url" in data

    def test_scan_qr_code(self, client, test_headers):
        response = client.post(
            "/api/v1/qr/scan",
            json={
                "merchant_id": "merchant-1",
                "qr_code": "test-qr-code",
                "amount": 100
            },
            headers=test_headers
        )
        # Should return success or proper error
        assert response.status_code in [200, 400, 404]

    def test_get_visit_history(self, client, test_headers):
        response = client.get(
            "/api/v1/qr/visits/customer-123",
            headers=test_headers
        )
        assert response.status_code in [200, 404]


class TestLoyaltyEndpoints:
    def test_get_loyalty_balance(self, client, test_headers):
        response = client.get(
            "/api/v1/loyalty/customer/customer-123/balance",
            headers=test_headers
        )
        assert response.status_code in [200, 404]
        if response.status_code == 200:
            data = response.json()
            assert "loyalty_points" in data or "points_balance" in data

    def test_redeem_points(self, client, test_headers):
        response = client.post(
            "/api/v1/loyalty/redeem",
            json={
                "merchant_id": "merchant-1",
                "customer_id": "customer-123",
                "reward_id": "reward-1"
            },
            headers=test_headers
        )
        assert response.status_code in [200, 400, 404]

    def test_apply_discount(self, client, test_headers):
        response = client.post(
            "/api/v1/loyalty/apply-discount",
            json={
                "customer_id": "customer-123",
                "amount": 100,
                "tier": "gold"
            },
            headers=test_headers
        )
        assert response.status_code in [200, 400, 404]


class TestAnalyticsEndpoints:
    def test_get_platform_analytics(self, client, test_headers):
        response = client.get(
            "/api/v1/analytics/platform",
            headers=test_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "total_customers" in data or "active_merchants" in data

    def test_get_merchant_analytics(self, client, test_headers):
        response = client.get(
            "/api/v1/analytics/merchant/merchant-1",
            headers=test_headers
        )
        assert response.status_code in [200, 404]
        if response.status_code == 200:
            data = response.json()
            assert isinstance(data, dict)

    def test_get_customer_analytics(self, client, test_headers):
        response = client.get(
            "/api/v1/analytics/customer/customer-1",
            headers=test_headers
        )
        assert response.status_code in [200, 404]
